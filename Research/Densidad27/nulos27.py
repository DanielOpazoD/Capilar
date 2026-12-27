"""Controles de densidad en matrices, sin compresión ni detección de retirada."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from laboratorio27 import sample,evaluate
from optica27 import decompose
from perfil27 import diagnostic,restricted


def trial(pair):
    kind,i=pair
    rng=np.random.default_rng(27200+i)
    light=float(rng.uniform(.8,8.2)) if kind in ('glare','local','tinted') else None
    gain=float(rng.uniform(.02,.13)) if kind=='gain' else 0.
    noise=.0 if kind=='flat' else float(rng.uniform(.001,.009))
    obs=sample(None,kind='local' if kind=='tinted' else kind,glare=light,gain=gain,
               noise=noise,gamma=float(rng.uniform(.8,1.24)),seed=1000+i)
    if kind=='tinted':
        t=obs['t']
        # Iluminante verde local, que rompe la hipótesis de neutralidad.
        obs['aligned']+=255.*10**(-t[:,None,None]/light)*[.005,.082,.054]
        obs['aligned']=np.clip(obs['aligned'],0.,255.)
    state=decompose(obs)
    return kind,diagnostic(state) is not None,'optical' in restricted(state)


def run(out):
    modes=('flat','noise','motion','gain','glare','local','tinted')
    report={mode:dict(n=0,projected=0,restricted=0) for mode in modes}
    with ProcessPoolExecutor(4) as pool:
        for mode,a,b in pool.map(trial,[(k,i) for k in modes for i in range(200)],chunksize=8):
            report[mode]['n']+=1
            report[mode]['projected']+=int(a)
            report[mode]['restricted']+=int(b)
    print(report)
    combined=dict(curves=evaluate(),controls=report)
    out.write_text(json.dumps(combined,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
