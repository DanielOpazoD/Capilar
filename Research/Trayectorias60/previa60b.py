"""Comparador 57 en su orden causal. No se exponen puntuaciones durante el desarrollo."""
import os,json,sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import preparar54,previa55,previa56,examen56,previa57,examen57,orden57
from banco60b import ROOT,BANK,SPLIT,save,verify,pool_init,previous_tag

def init():
    pool_init()
    preparar54.signal.__defaults__ = (ROOT,)

def obtain(k):
    packet = json.loads((ROOT/f'base57-{k}.json').read_text())
    assert packet['source']==previous_tag()
    return packet['rows']

def main(names):
    verify()
    h = previous_tag()
    pool_init()
    with (patch.multiple(previa57,ROOT=ROOT,BANK=BANK,SPLIT=SPLIT,init=init,verify=verify),
          patch.object(examen57,'BANK',BANK),patch.multiple(orden57,ROOT=ROOT,BANK=BANK),
          ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=init) as pool):
        for k in names:
            dest = ROOT/f'base57-{k}.json'
            if dest.exists():
                continue
            previa57.main([k])
            ready = examen57.read(k,pool)
            with patch.object(orden57,'frozen',lambda name,key:ready):
                rows = orden57.adjusted(k,examen57.sealed())
            assert h==previous_tag() and len(rows)==len(BANK[k][1])*SPLIT[k][2]
            save(dest,dict(source=h,rows=rows))
            print('comparador 57',k,len(rows),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
