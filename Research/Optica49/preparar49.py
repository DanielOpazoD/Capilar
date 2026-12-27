"""Primero reconstruir descriptores. La asignación de manos se realiza después."""
import numpy as np
import sys
from cache49 import data,ROOT
from optica49 import batch,support

def optical_cache(name):
    a,rows = data(name)
    x = batch(a)
    g = batch(a,support)
    np.savez(ROOT/(name+'-luz.npz'),x=x,g=g,keys=[r['key'] for r in rows],
              has=a['rest'].sum((1,2))>0,q=a['quality'],at=a['at'],onset=a['onset'])
    print(name,x.shape,g.shape,flush=True)

if __name__=='__main__':
    for k in sys.argv[1:]:
        optical_cache(k)
