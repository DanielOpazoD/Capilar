"""Localización en las imágenes efectivamente utilizadas. Solo después de fijar las cifras."""
import numpy as np
import os
from concurrent.futures import ProcessPoolExecutor
from banco45 import load_track
from sitio51 import audit,geometry
from seguir51 import motion
from preparar51 import pool_init,files
from resumen53 import BANK,DATA,read,pretty

def inspect(job):
    k,r = job
    m = r['reader']
    path,f = files(BANK[k][0],r)
    z = load_track(f)
    e = r['predictions']['53']['value']
    v = motion(path,z,e['at'])
    v.update(stamps=z['at'][v['ids']],delta=z['delta'][v['ids']],shift=np.asarray(m['anchor'])-v['base'])
    return k,r['key'],audit(r,v,geometry(r,r['shift']))['optico']

def main():
    banks = read()
    jobs = [(k,r) for k,rows in banks.items() for r in rows if r['predictions']['53']['value']
           and 'index' in r['diag'] and r['variant']!='nulo']
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        a = list(pool.map(inspect,jobs,chunksize=3))
    out = {}
    for name,rows in banks.items():
        v = [t for k,_,t in a if k==name]
        out[name] = dict(emitted=sum(bool(r['predictions']['53']['value']) for r in rows),
            mapped=len(v),center_inside=sum(t['center_ok'] for t in v),
            any_neighbor=sum(t['neighbor']>0 for t in v),median_p95=float(np.median([t['p95'] for t in v])) if v else None,
            center_half=float(np.mean([t['center_half'] for t in v])) if v else None)
    pretty(DATA/'Centro.json',out)
    print(out)

if __name__=='__main__':
    main()
