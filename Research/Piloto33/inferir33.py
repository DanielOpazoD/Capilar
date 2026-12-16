"""Predicciones individuales de los siete brazos. No accede a los manifiestos."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import torch

from series33 import ROOT,signals
from red33 import ARMS,SEEDS,ensemble


def weights(arm):
    return sha256(b''.join((ROOT/f'{arm}-{seed}.pt').read_bytes() for seed in SEEDS)).hexdigest()


def predictions(raw):
    from dilatar33 import NAME,EXTRA
    extra=ensemble(ROOT,NAME,raw,EXTRA)
    return np.stack([ensemble(ROOT,arm,raw) for arm in ARMS]+[extra],1)


def run(bank):
    data=signals(bank)
    inputs=data['raw']
    folder=ROOT/'pred'
    folder.mkdir(exist_ok=True)
    digest=sha256(inputs.tobytes()).hexdigest()
    for arm in ARMS:
        dest=folder/f'{bank}-{arm}.npz'
        if dest.exists():
            with np.load(dest) as f:
                if str(f['weights'])==weights(arm) and str(f['source'])==digest:
                    continue
        # Conservar las tres ejecuciones para que una media no esconda inestabilidad.
        v=np.stack([ensemble(ROOT,arm,inputs,(s,))[:,:4] for s in SEEDS],1)
        if not np.isfinite(v).all():
            raise ValueError('Predicción no finita')
        with dest.with_suffix('.part').open('wb') as f:
            np.savez(f,values=v,weights=weights(arm),source=digest,keys=data['keys'][data['reasons']==''])
        dest.with_suffix('.part').replace(dest)
        print(bank,arm,flush=True)


def read(bank,keys):
    out=[]
    seeds=[]
    for arm in ARMS:
        with np.load(ROOT/'pred'/f'{bank}-{arm}.npz') as f:
            if str(f['weights'])!=weights(arm) or not np.array_equal(keys,f['keys']):
                raise ValueError('Predicciones desalineadas')
            v=f['values']
            out.append(np.column_stack([v.mean(1),v[:,:,0].std(1)]))
            seeds.append(v[:,:,0])
    with np.load(ROOT/'pred'/f'{bank}-extra.npz') as f:
        if not np.array_equal(f['keys'],keys):
            raise ValueError('Desalineación del reloj auxiliar')
        # Solo se combina su estimación. No participa en la confianza.
        out.append(np.column_stack([f['pred'],np.zeros((len(keys),4))]))
    return np.stack(out,1),np.stack(seeds,1)


if __name__=='__main__':
    torch.set_num_threads(3)
    for name in sys.argv[1:]:
        run(name)
