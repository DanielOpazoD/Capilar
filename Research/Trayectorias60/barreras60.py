"""Descomponer abstenciones y falsas alarmas sin alterar la política de publicación."""
from collections import Counter
import numpy as np
from banco60 import HERE,save
from informe60 import read,main,replica,sealed
from elegido60 import tag,SELECTED
from historia60 import proxies

def vetoes(r):
    w=r['w']
    _,_,g=proxies(r['reader'],None,r['obs56'],r['obs57'],r['x'],w)
    a=r['pack']['local']
    post=np.asarray(w['post'])
    checks = dict(
        registro=g[0]>.5 and min(g[7],g[13])>2. and abs(g[9]-g[15])<.15 and max(abs(g[[2,3,9,15]]))<.22,
        calidad=g[-4]<.03 and g[-7]>.22,
        persistencia=post[3]<.1 and post[6]>.17 and max(abs(post[[13,18,23,28]]))<.105,
        mapas=g[19]>.87, cruce=a['prob']>.80 and a['temporal']>.48,
        riesgo=a['hit'][0]>.54 and a['risk'][0]<.65, zonas=a['stability'][0]>.50,
        tiempo=0.<a['age']<5.)
    assert all(checks.values())==a['authorized']
    return [k for k,v in checks.items() if not v]

def describe(rows):
    def state(r):
        d = r['predictions'][SELECTED]
        if d['fp']:
            return 'prematura' if d['early'] else 'falso'
        if d['ok']:
            return 'acierto' if d['hit'] else 'fuera_de_tolerancia'
        if r.get('pack'):
            return 'sin_permiso'
        if not r['reader'].get('m'):
            return 'sin_mapa'
        return 'sin_relojes_alineados' if not (r.get('w') or {}).get('cal') else 'veto_o_espera'
    states = Counter(map(state,rows))
    withheld = [r for r in rows if state(r)=='sin_permiso']
    both,alone=Counter(),Counter()
    for r in withheld:
        reasons=vetoes(r)
        assert reasons
        both.update(reasons)
        if len(reasons)==1:
            alone.update(reasons)
    admissible = [r for r in withheld if r['T'] is not None and r['start']+r['T']<=r['pack']['at']+1.e-7]
    def hits(r):
        p=r['pack']
        available=min(10.,p['at']-p['onset'])
        def good(x):
            return 0.<x<=available and abs(x-r['T'])<.5
        return int(good(p['local']['age'])),int(any(map(good,p['local']['c'])))
    scores = [hits(r) for r in admissible]
    return dict(n=len(rows),estado=states,razones_simultaneas=both,razon_unica=alone,cruce_previo=len(scores),
        mezcla_acertaba=sum(k for k,j in scores),alguno_acertaba=sum(j for k,j in scores),
        mezcla_o_alguno=sum(max(k,j) for k,j in scores))

if __name__=='__main__':
    all_rows=sum((sum(read(k,h).values(),[]) for k,h in ((main,sealed()),(replica,tag()))),[])
    yes=[r for r in all_rows if r['T'] is not None]
    out=dict(sello=tag(),positivos=describe(yes),controles=describe([r for r in all_rows if r['T'] is None]))
    out['duracion']={str(lo):describe([r for r in yes if lo<=r['T']<hi]) for lo,hi in [(0,3),(3,5),(5,8),(8,10.001)]}
    out['contexto']={k:describe([r for r in yes if bool(r[k])]) for k in ('glove','spec')}
    save(HERE/'datos/Barreras.json',out)
    print(out['positivos'],out['controles'],out['duracion']['8'])
