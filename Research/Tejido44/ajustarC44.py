"""44C. Misma regla de decisión. Solo recalibrar la banda del reloj reentrenado."""
import json
import numpy as np
import torch
from ajustar44 import run,order_stat
from piloto44 import develop
from estable44 import load
from politica44 import config
from banco44 import ROOT,save
from fija44 import BASE,infer,hashes


def rows(name):
    for r,_,seq,rest in develop(name):
        z = load(name,r)
        yield r,infer(z,18.-1./r['fps']),seq,rest


def fit():
    torch.set_num_threads(1)
    cfg = dict(config(),weights=hashes())
    dev = list(rows('desarrollo'))
    report,_ = run(dev,cfg)
    print('Desarrollo',report,flush=True)
    cal,scores = run(rows('calibracion'),cfg)
    n = len(scores)
    level = .9 if n>=9 else .8 if n>=4 else None
    factor = order_stat(scores.values(),level) if level else max(scores.values(),default=2.)
    cfg.update(factor=factor,calibration=dict(hands=n,level=level,summary=cal))
    print('Calibración',cal,factor,flush=True)
    save(BASE/'desarrollo.json',report)
    save(BASE/'politica.json',cfg)


if __name__=='__main__':
    fit()
