"""Procesar lotes sin guardar imágenes intermedias."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from extraer import traces
from leer import sample
from rasgos import pack
import os,sys,numpy as np

def run(item):
    path,out=item
    if out.exists():return
    z=traces(*sample(path))
    np.savez(out,**(z or {}))

if __name__=='__main__':
    for folder in map(Path,sys.argv[1:]):
        out=Path('traces')/folder.parents[1].name/folder.name
        out.mkdir(exist_ok=True,parents=True)
        files=sorted(folder.glob('*.mp4'))
        if not files:raise ValueError('Sin archivos')
        with ProcessPoolExecutor(int(os.getenv('THREADS','4'))) as pool:
            for n,_ in enumerate(pool.map(run,[(p,out/(p.stem+'.npz')) for p in files],chunksize=4),1):
                if n%100==0:print(folder,n,flush=True)
        pack(out)
