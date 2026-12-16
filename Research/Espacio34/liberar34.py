"""Verificación independiente de la retirada en todos los candidatos extra, sin etiquetas."""
import json
import sys
import numpy as np
import torch
from rejilla34 import ROOT,source
from retirada34 import confirm

def process(bank):
    dest=ROOT/'retiro'
    dest.mkdir(exist_ok=True)
    path=dest/(bank+'.json')
    out=json.loads(path.read_text()) if path.is_file() else {}
    for folder in ('referencia','adicional'):
        loc=ROOT/folder/(bank+'.npz')
        if not loc.exists():
            continue
        with np.load(loc) as f:
            if not len(f['keys']):
                continue
            for k,rest,admit,i in zip(f['keys'],f['rest'],f['admit'],f['info'],strict=True):
                if not rest or admit or k in out:
                    continue
                out[str(k)]=confirm(source(bank)/'clips'/(k+'.mp4'),float(i[0]))
    path.write_text(json.dumps(out,allow_nan=False)+'\n')
    print(bank,'revisado',flush=True)


if __name__=='__main__':
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        process(name)
