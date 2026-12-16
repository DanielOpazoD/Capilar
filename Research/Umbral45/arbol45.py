"""Calibrar una probabilidad empírica de paso y un ajuste temporal, sin usar el reposo."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import numpy as np
from banco45 import ROOT

NAMES = ('color','net','ct','pt','signal','mid_d','mid_delta','pre_delta','mid_err','peak',
         'mid_field','mid_core','red_sd','color_sd','rank_rho','rank_align','color_debt',
         'red_debt','fase_early','fase_late','luz_exc','luz_rate','pre_d','fase_passage')


def digest():
    return sha256((ROOT/'paso.npz').read_bytes()).hexdigest()


def predictors(v,k):
    d = v['data']
    return [d.get(c,0.) for c in k]


def matrix(rows,names):
    return np.asarray([predictors(r,names) for r in rows],dtype='f')


def infer(rows,model):
    if not rows:
        return
    x = matrix(rows,model['columns'])
    f,lim,l,r,v = [model[k] for k in ('feat','threshold','left','right','values')]
    nodes = np.zeros((len(x),len(f)),dtype=int)
    trees = np.arange(len(f))[None]
    for _ in range(9):
        idx = f[trees,nodes]
        go = x[np.arange(len(x))[:,None],idx]<=lim[trees,nodes]
        nodes = np.where(go,l[trees,nodes],r[trees,nodes])
    score = v[trees,nodes].mean(1)
    a = (matrix(rows,NAMES)-model['mu'])/model['sd']
    delta = (a.clip(-2.5,2.5)@model['coef']+model['base']).clip(-1.5,1.5)
    for i,u in enumerate(rows):
        u.update(score=float(score[i]),correction=float(delta[i]))


@lru_cache(None)
def load():
    with np.load(ROOT/'paso.npz',allow_pickle=False) as f:
        return {k:f[k] for k in f.files}
