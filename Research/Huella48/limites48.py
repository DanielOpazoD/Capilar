"""Análisis posterior de sensibilidad con la curva latente sin cámara ni ruido."""
from collections import Counter
import json
import numpy as np
from banco47 import curve as standard
from suave48 import curve as smooth
from contraste48 import curve as intervention
from examen48 import HERE,read,SETS,sealed

def probe(row):
    f = {'suave':smooth,'contraste':intervention}.get(row['source'],standard)
    t = np.arange(9801)*.001
    y = np.asarray(f(t,row))
    if row['group']=='control':
        return {}
    assert abs(y[0]-1.)<.00001
    if row['T'] is not None:
        assert abs(float(f(row['T'],row))-.10)<1.e-6
    def first(prefix,final):
        # Qué pasaría si el primer y último valores observados definieran todo el rango.
        a = round(prefix*1000)
        end = y[-1] if final else 0.
        if y[a]<=end+.0000001:
            return None
        q = end+.10*(y[a]-end)
        seen = np.flatnonzero(y[a:]<=q+1.e-12)
        return float(t[a+seen[0]]) if len(seen) else None
    return {'inicio_oculto':first(.5,False),'final_truncado':first(0.,True),
            'ambos':first(.5,True),'dos_extremos_conocidos':first(0.,False)}

def aggregate(items):
    x = [r for r in items if r['T'] is not None]
    out = dict(n=len(items),positivos=len(x),
        motivos=dict(Counter(r['diagnostico']['motivo'] for r in x if not r['predictions']['48']['value'])))
    for name in ('inicio_oculto','final_truncado','ambos','dos_extremos_conocidos'):
        er = np.array([r['sens'][name]-r['T'] for r in x if r['sens'].get(name) is not None])
        out[name] = dict(n=len(er),biasMedian=float(np.median(er)) if len(er) else None,
             mae=float(abs(er).mean()) if len(er) else None,hit=int(sum(abs(er)<.50)),
             sin_cruce_con_numero=sum(r['sens'].get(name) is not None and r['T'] is None for r in items))
    return out

if __name__=='__main__':
    sealed()
    data = []
    for k in SETS:
        for r in read(k):
            data.append(dict(r,sens=probe(r)))
    groups = {f'{a}-{b}':[r for r in data if r['T'] and a<=r['T']<b]
              for a,b in ((0,2),(2,4),(4,6),(6,8),(8,10))}
    groups.update(pausa=[r for r in data if r['group']=='retoma'],
             detencion=[r for r in data if r['group']=='parcial' and r.get('variant')!='activo'],
             activos=[r for r in data if r.get('variant')=='activo'])
    out = {k:aggregate(v) for k,v in groups.items()}
    (HERE/'datos'/'Limites48.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    for k,v in out.items():
        print(k,v['n'],[v[name]['biasMedian'] for name in ('inicio_oculto','final_truncado','ambos')],v['ambos'])
