"""Sensibilidad a la cola y al cruce monótono. Mantiene fijo el seguimiento original."""
import numpy as np
import torch
from campos35 import AXIS,ROOT,read,grid
from cruce35 import crossing
from laboratorio35 import save,report,pairs,manifest
from red35 import infer
from optica35 import encode
from evaluar35 import pair_report
from evaluar33 import weights,bounds


def estimate(x):
    ans=[]
    for sub in np.array_split(x,(len(x)+47)//48):
        z=encode(sub)
        m=sub[:,:,-1]
        curves={k:infer(z,m,k,curves=True)[1] for k in ('tejido','ritmo')}
        for i,row in enumerate(m):
            ans.append(crossing(row,{k:v[i] for k,v in curves.items()}))
    return ans


def run():
    keys,_,x=read('examen')
    truth=manifest('examen')
    with np.load(ROOT/'base/examen.npz') as f:
        if not np.array_equal(keys,f['keys']):
            raise ValueError('Orden inconsistente')
        selected=f['admit']&np.array([bool(truth[k]['T']) and not truth[k]['replica'] for k in keys])
    rows=[dict(bank='examen',group=truth[k]['seed'],**truth[k]) for k in keys[selected]]
    full=estimate(x[selected])
    for r,y in zip(rows,full,strict=True):
        if y is not None:
            r['isotonic']=y
    sample=[(a,b) for a,b in pairs(rows,'adyacentes') if 'isotonic' in a and 'isotonic' in b]
    w,ix=weights([a for a,b in sample])
    w=w[:,ix]
    y=np.array([b['isotonic']-a['isotonic'] for a,b in sample])
    t=np.array([b['T']-a['T'] for a,b in sample])
    # Cortar la serie un segundo antes del verdadero cruce. El tiempo real solo
    # dicta el corte del ensayo. El lector recibe la serie truncada sin etiquetas.
    cut=[]
    slow=[r for r in rows if r['T']>=6.]
    for r in slow:
        with np.load(ROOT/'trazas/examen'/(r['key']+'.npz')) as f:
            ok=f['t']+float(f['onset'])<=r['start']+r['T']-1.
            clip={k:f[k][ok] for k in ('t','a','xy','quality')}
            if ok.any() and clip['t'][-1]>=10.:
                cut.append(grid(dict(clip,tip=f['tip'])))
    early=estimate(np.stack(cut)) if cut else []
    out=dict(all=report(rows,'isotonic'),slow=report(slow,'isotonic'),
             pairs=dict(n=len(t),slope=float(t@y/(t@t)),ci=bounds((w@(y*t))/(w@(t*t))),
                        mean=float(y.mean()),true=float(t.mean())),
             cut=dict(total=len(slow),short=len(slow)-len(cut),adequate=len(cut),
                      premature=sum(t is not None for t in early)))
    save(ROOT/'cruce.json',out)
    print(out['pairs'],out['cut'])


if __name__=='__main__':
    torch.set_num_threads(2)
    run()
