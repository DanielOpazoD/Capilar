"""Reproducir las dos oportunidades en orden también para la puerta adicional de 54."""
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import json,os,sys,time,tempfile,subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from banco47 import decode
from banco54 import HERE,ROOT,BANK,EXAMS,save
from preparar51 import files,pool_init
from candidato54 import analyze,decide,EPS
from orden53 import conflict
from examen54 import sealed,results,evaluate,report
import verificar54

def tag():
    base = sealed()
    for line in (HERE/'orden.sha256').read_text().splitlines():
        h,name = line.split()
        if sha256((HERE/name).read_bytes()).hexdigest()!=h:
            raise ValueError('Cambió '+name)
    return sha256(base.encode()+(HERE/'orden.sha256').read_bytes()).hexdigest()

def earliest(path,meta):
    if not conflict(meta):
        return meta
    at = meta['calls'][0]['at']
    t = decode(path)[0]
    n = int(np.searchsorted(t,at+EPS,side='right'))
    if not 0<n<len(t):
        raise ValueError('No se pudo identificar el primer control.')
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp)/'anterior.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:v:0',
            '-frames:v',str(n),'-c:v','copy',str(first)],check=True)
        u = decode(first)[0]
        if len(u)!=n or not np.allclose(u,t[:n],atol=.0001,rtol=0.):
            raise ValueError('El primer control no se pudo verificar.')
        before = analyze(first)
        e,d = decide(before)
        if e or d['wait']:
            return before
    return meta

def run(path):
    return decide(earliest(path,analyze(path)))

def fix(job):
    k,r,h = job
    m = r['reader']
    frozen = r['predictions']['54']
    if conflict(m):
        earlier = earliest(files(BANK[k][0],r)[0],m)
        changed = earlier is not m
        if changed:
            updated = evaluate(dict(r,reader=earlier))
            for key in ('53','reloj'):
                updated['predictions'][key] = r['predictions'][key]
            updated['before'] = r['before']
            r = updated
    else:
        changed = False
    r = dict(r,conflict=conflict(m),corrected=changed)
    r['predictions']['sellado'] = frozen
    if r['conflict']:
        dest = ROOT/'pruebas'/(r['key']+'.json')
        if dest.exists() and json.loads(dest.read_text())['seal']!=h:
            dest.rename(dest.with_suffix('.original'))
    with patch.object(verificar54,'run',run):
        # Las verificaciones ya calculadas se reutilizan solo fuera de las rutas afectadas.
        r['proof'] = verificar54.check((k,r,h if r['conflict'] else sealed_cached(h)))
    return r

from functools import lru_cache
@lru_cache(None)
def sealed_cached(h):
    return sealed()

def main():
    h = tag()
    (ROOT/'pruebas').mkdir(exist_ok=True)
    st = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8')),initializer=pool_init) as pool:
        for k in EXAMS:
            orig = results(k,sealed())
            jobs = [(k,r,h) for r in orig]
            fixed = []
            for j,r in enumerate(pool.map(fix,jobs),1):
                fixed.append(r)
                if j%240==0:
                    print(k,j,round(time.monotonic()-st,1),flush=True)
            assert h==tag()
            save(ROOT/f'orden-{k}.json',dict(seal=h,rows=fixed))
            print('reorden',k,sum(r['conflict'] for r in fixed),sum(r['corrected'] for r in fixed),flush=True)
            report(k,fixed)

if __name__=='__main__':
    main()
