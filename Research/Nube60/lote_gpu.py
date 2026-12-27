"""Dos entrenamientos completos en una asignación. Mismo orden por mano, nuevos lotes."""
from pathlib import Path
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch

CLOUD = bool(os.environ.get('CLOUD_RUN_JOB'))
if CLOUD:
    sys.path.insert(0,'/piloto')
import acelerador as net


def schedule(data, seed):
    if not seed:
        return data
    rng = np.random.default_rng(seed)
    result = []
    for x in data:
        ix = rng.permutation(len(x['base']))
        result.append({k:v[ix] for k,v in x.items()})
    return result


def batch(root, dest, device):
    start = time.perf_counter()
    torch.set_num_threads(1)
    torch.set_float32_matmul_precision('highest')
    data = net.load_bank(root)
    report = dict(bank=net.BANK,device=device,models=1920,seeds=[],
                  script=sha256(Path(__file__).read_bytes()).hexdigest(),
                  model=sha256(Path(net.__file__).read_bytes()).hexdigest())
    for seed in (0,618171):
        where = dest / str(seed)
        where.mkdir(exist_ok=True,parents=True)
        runs = net.sweep(schedule(data,seed),device,where)
        elapsed = sum(t['epochs_s'][-1][1] for r in runs for t in r['timings'])
        weights = sha256((where/'red.npz').read_bytes()).hexdigest()
        report['seeds'].append(dict(order=seed,train_s=elapsed,weights=weights,folds=runs))
    report['wall_s']=time.perf_counter()-start
    (dest/'lote.json').write_text(json.dumps(report,allow_nan=False))
    print('Lote de 1920 redes',report['wall_s'],flush=True)


if __name__=='__main__':
    if CLOUD:
        from google.cloud import storage
        import traslado
        assert int(os.environ['CLOUD_RUN_TASK_COUNT'])==1
        folder=Path('/tmp/lote')
        batch(Path('/piloto'),folder,'cuda')
        bucket=storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
        for name in ('lote.json','0/red.npz','618171/red.npz'):
            bucket.blob('resultado/lote/'+name).upload_from_filename(str(folder/name),if_generation_match=0)
        traslado.fit(Path(__file__).with_name('ajuste.npz'),folder,'cuda')
        for name in ('ajuste.json','regla.npz'):
            bucket.blob('resultado/lote/'+name).upload_from_filename(str(folder/name),if_generation_match=0)
    else:
        from comparar import BASE,FOLDER
        batch(FOLDER,BASE/'lote-metal','mps')
