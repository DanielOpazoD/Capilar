"""Aplica los pesos de la ronda 27 sin reentrenarlos."""
from pathlib import Path
import sys
import json
import escenas27
from focos27 import SETS
import extraer27,auditor27,base27


def prepare(z,w,b,split):
    import torch
    from combinar27 import decision,features,save_preds
    torch.set_num_threads(3)
    escenas27.SETS.update(SETS)
    extraer27.extract(z,z,split)
    auditor27.run(z,z,split)
    base27.prepare(z,w,b,split)
    data=features(z,w,split)
    params=json.loads((z/'mezcla.json').read_text())
    for p in data.values():
        decision(p,params)
    save_preds(z/split/'pred27.jsonl',data)


if __name__=='__main__':
    for s in sys.argv[4:]:
        prepare(*map(Path,sys.argv[1:4]),s)
