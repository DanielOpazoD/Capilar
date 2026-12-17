"""Relectura exploratoria de las mismas visitas, sin reentrenar etapas previas."""
import csv,json
from collections import Counter
from pathlib import Path
import numpy as np
from banco59 import HERE,OUT,EXAMS as A,pool_init,save
from examen59 import sealed,results,overview,compare,isolated
from lectura59 import tag,SELECTED
from banco59b import ROOT as SECOND,EXAMS as B
from candidato52 import decide as c52
from candidato53 import decide as c53,legacy
from candidato54 import decide as c54
from candidato55 import decide as c55
from candidato56 import decide as c56
from candidato57 import decide as c57
from candidato58 import decide as c58
from candidato58b import decide as c58b
from candidato59 import decide as c59

KEYS = ('50','51','52','53','54','55','56','57','58A','58B','59')

def project(r):
    m = r['reader']
    v,l,x,w = (r.get(n) for n in ('obs56','obs57','x','w'))
    events = [m['e'],m['e51'],c52(legacy(m,m['calls']))[0],c53(m)[0],c54(m)[0],c55(m)[0],
              c56(m,v)[0],c57(m,v,l)[0],c58(m,v,l,x,'reloj')[0],c58b(m,v,l,x)[0],
              c59(m,v,l,x,w,SELECTED)[0]]
    assert events[-2]==r['predictions']['58B']['value']
    assert events[-1]==r['predictions'][SELECTED]['value']
    return dict(seed=r['seed'],key=r['key'],T=r['T'],bank=r['bank'],spec=r['spec'],glove=r['glove'],
            n=r['n'],start=r['start'],variant=r['variant'],predictions={k:isolated(e,r) for k,e in zip(KEYS,events,strict=True)})

def paired(rows):
    # Banda simultánea exploratoria para los 10 pasos de aciertos y los 10 de cobertura.
    seeds = sorted({r['seed'] for r in rows})
    ix = {s:i for i,s in enumerate(seeds)}
    y = np.zeros((len(ix),2,len(KEYS)))
    for r in rows:
        for j,k in enumerate(KEYS):
            p = r['predictions'][k]
            y[ix[r['seed']],:,j] += [p['hit'],p['ok']]
    changes = np.diff(y,axis=2).reshape(len(ix),-1)
    total = changes.sum(0)
    weights = np.random.default_rng(59047).multinomial(len(ix),np.full(len(ix),1./len(ix)),size=5000)
    errors = weights@changes-total
    sd = errors.std(0)
    crit = np.percentile(np.max(np.abs(errors)/sd.clip(1.e-8),axis=1),95)
    interval = np.c_[total-crit*sd,total+crit*sd].reshape(2,-1,2)
    result = {}
    for j,(a,b) in enumerate(zip(KEYS,KEYS[1:])):
        q = compare(rows,b,a)
        q['simultaneo'] = dict(aciertos=interval[0,j].tolist(),validas=interval[1,j].tolist())
        result[b] = q
    result['50a59'] = compare(rows,'59','50')
    return result

def all_rows():
    seal = sealed()
    saved = tag()
    for k in A:
        for r in results(k,seal):
            yield project(r)
    for k in B:
        d = json.loads((SECOND/f'resultados-{k}.json').read_text())
        assert d['seal']==saved
        for r in d['rows']:
            yield project(r)

def main():
    pool_init()
    rows = list(all_rows())
    assert len({r['key'] for r in rows})==4344 and len({r['seed'] for r in rows})==560
    final = overview(rows,KEYS)
    steps = paired(rows)
    strat = {}
    for k in ('spec','glove','n','variant','bank'):
        for v in {r[k] for r in rows}:
            strat[f'{k}={v}'] = overview([r for r in rows if r[k]==v],('50','54','58B','59'))
    for a,b in ((0,3),(3,5),(5,8),(8,10.001)):
        strat[f't={a}'] = overview([r for r in rows if r['T'] and a<=r['T']<b],('50','54','58B','59'))
    save(HERE/'datos/Trayectoria.json',dict(resumen=final,diferencias=steps,estratos=strat))
    with (OUT/'Trayectoria.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['etapa','videos','cruces','validas','aciertos','mae','falsos','prematuros','abstenciones',
                    'cambio_aciertos','limite_inferior_simultaneo','limite_superior_simultaneo'])
        for k,q in final.items():
            a = steps[k] if k!='50' else None
            vals = [q[n] for n in ('n','yes','ok','hits','mae','fp','early','silent')]
            ci = [a['delta']['aciertos']['change'],*a['simultaneo']['aciertos']] if a else ['']*3
            w.writerow([k,*vals,*ci])
            print(k,vals,ci,flush=True)
    print('50 a 59',steps['50a59'])

if __name__=='__main__':
    main()
