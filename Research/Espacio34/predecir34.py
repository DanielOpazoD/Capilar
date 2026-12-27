"""Inferencia ciega, reutilizable por brazo. Verifica la correspondencia de pesos y trayectorias."""
from hashlib import sha256
import sys
import time
import numpy as np
import torch
from red34 import SEEDS,ARMS,infer
from rejilla34 import inputs,ROOT


def weights(arm):
    return sha256(b''.join((ROOT/'pesos'/f'{arm}-{seed}.pt').read_bytes() for seed in SEEDS)).hexdigest()


def predict(bank,arm):
    keys,hashes,x=inputs(bank)
    folder=ROOT/'pred'
    folder.mkdir(exist_ok=True)
    dest=folder/f'{bank}-{arm}.npz'
    fingerprint=weights(arm)
    data=sha256(x.tobytes()).hexdigest()
    if dest.exists():
        with np.load(dest) as f:
            if str(f['model'])==fingerprint and str(f['source'])==data and np.array_equal(keys,f['keys']):
                return
    start=time.monotonic()
    y=infer(x,arm)
    if not np.isfinite(y).all():
        raise ValueError('Salida no finita')
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,values=y,model=fingerprint,source=data)
    dest.with_suffix('.part').replace(dest)
    print(bank,arm,round(time.monotonic()-start,1),flush=True)


def read(bank,keys):
    outputs=[]
    for arm in ARMS:
        with np.load(ROOT/'pred'/f'{bank}-{arm}.npz') as f:
            if not np.array_equal(keys,f['keys']) or str(f['model'])!=weights(arm):
                raise ValueError('Predicciones o claves distintas')
            outputs.append(f['values'].astype(float))
    return np.stack(outputs,1)


if __name__=='__main__':
    torch.set_num_threads(2)
    for arm in ARMS if sys.argv[1]=='todos' else [sys.argv[1]]:
        for bank in sys.argv[2:]:
            predict(bank,arm)
