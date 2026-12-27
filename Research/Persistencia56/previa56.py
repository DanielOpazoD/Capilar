"""Preparar el comparador cronológico sin abrir la puntuación de la nueva ronda."""
import json,os,sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import previa55
import preparar54
from banco56 import BANK,ROOT,SPLIT,old,save,pool_init,verify,files
from muestras55 import populate,NAMES
from calibrar55 import apply
from examen55 import sealed
from candidato55 import decide,first,SPACE,TIME,conflict

def init():
    pool_init()
    preparar54.signal.__defaults__ = (ROOT,)

def reference(r,folder):
    m = r['reader']
    for name,models in [('55',SPACE),('55T',TIME)]:
        earlier = first(files(folder,r)[0],m,models)
        e,d = decide(earlier,True,models)
        if earlier is not m and name=='55':
            r['primera'] = earlier
        r[name] = e
    return r

def obtain(k):
    d = json.loads((ROOT/f'previo-{k}.json').read_text())
    assert d['sello']==sealed()
    return d['rows']

def prepare(keys):
    verify()
    h = sealed()
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=init) as pool:
        for k in keys:
            dest = ROOT/f'previo-{k}.json'
            if dest.exists():
                continue
            with patch.object(old,'ROOT',ROOT),patch.dict(old.BANK,BANK),patch.dict(old.SPLIT,SPLIT),patch.object(previa55,'ROOT',ROOT):
                if not (ROOT/f'lector-{k}.json').exists():
                    previa55.video(k,pool,previa55.tag())
                rows = previa55.obtain(k)
                populate(rows,k,pool)
                apply([r['reader'] for r in rows],NAMES)
                out = [reference(r,BANK[k][0]) for r in rows]
            assert sealed()==h
            save(dest,dict(sello=h,rows=out))
            print('base',k,len(out),flush=True)

if __name__=='__main__':
    prepare(sys.argv[1:] or list(BANK))
