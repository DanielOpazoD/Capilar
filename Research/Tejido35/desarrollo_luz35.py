"""Inspección de la separación óptica restringida a formación y desarrollo."""
from collections import defaultdict
import sys
import numpy as np
from predecir35 import observed
from campos35 import ROOT,read
from laboratorio35 import manifest


def inspect(bank):
    if bank not in ('forma','elige','focos'):
        raise ValueError('Solo desarrollo')
    keys,_,x=read(bank)
    vals=np.concatenate([observed(v)[2] for v in np.array_split(x,(len(x)+47)//48)])
    truth=manifest(bank)
    idx=defaultdict(list)
    for i,k in enumerate(keys):
        r=truth[k]
        idx['T' if r['T'] else r['kind']].append(i)
    print(bank,flush=True)
    for k,ix in idx.items():
        table=np.quantile(vals[ix,:7],[.10,.50,.90],axis=0)
        print(k,len(ix),table.round(3).tolist(),flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        inspect(name)
