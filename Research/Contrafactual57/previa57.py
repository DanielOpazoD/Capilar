"""Reproducir el lector 56 sin dar a 57 información sobre el diseño de cada toma."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os,sys,json
import preparar54,previa56,examen56
from banco57 import ROOT,BANK,SPLIT,save,verify,pool_init

def init():
    pool_init()
    preparar54.signal.__defaults__ = (ROOT,)

def obtain(k):
    a = json.loads((ROOT/f'base-{k}.json').read_text())
    assert a['seal']==examen56.sealed()
    return a['rows']

def main(names):
    verify()
    h = examen56.sealed()
    pool_init()
    with patch.multiple(previa56,ROOT=ROOT,BANK=BANK,SPLIT=SPLIT,init=init,verify=verify),patch.object(examen56,'BANK',BANK):
        with ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=init) as pool:
            for k in names:
                dest = ROOT/f'base-{k}.json'
                if dest.exists():
                    continue
                previa56.prepare([k])
                out = examen56.read(k,pool)
                assert len(out)==len(BANK[k][1])*SPLIT[k][2]
                assert h==examen56.sealed()
                save(dest,dict(rows=out,seal=h))
                print('comparador 56',k,len(out),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
