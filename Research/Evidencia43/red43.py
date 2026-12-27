"""Lectura óptica por muestra. No hay posición temporal, duración, RNN ni contador de muestras."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from banco43 import ROOT,AXIS
from representacion40 import optics

SEEDS = (4307,4337,4373)


def features(z,mask):
    # Excluir calidad del seguimiento (índice 9) y las coordenadas. No hay tiempo como predictor.
    z = np.delete(z,9,axis=2).astype('f')
    # Referencia fija de la primera zona visible tras soltar. No es el color de reposo.
    view = mask[:,2:8,None]
    ref = (z[:,2:8]*view).sum(1,keepdims=True)/view.sum(1,keepdims=True).clip(1.)
    return np.concatenate((z,z-ref),2)*mask[:,:,None]


class Level(nn.Module):
    def __init__(self):
        super().__init__()
        self.base = nn.Sequential(nn.Linear(158,112),nn.SiLU(),nn.Linear(112,96),nn.SiLU())
        self.delta = nn.Sequential(nn.Linear(96,96),nn.SiLU(),nn.Dropout(.12),nn.Linear(96,96))
        self.head = nn.Sequential(nn.Linear(96,56),nn.SiLU(),nn.Linear(56,4))

    def forward(self,x):
        h = self.base(x)
        level,scale,passed,zero = self.head(h+self.delta(h)).unbind(-1)
        return level-2.,scale.clamp(-3.,1.),passed,zero


@lru_cache(len(SEEDS))
def network(seed):
    checkpoint = torch.load(ROOT/'pesos'/f'nivel-{seed}.pt',map_location='cpu',weights_only=True)
    net = Level()
    net.load_state_dict(checkpoint['state'])
    return net.eval(),checkpoint['mu'],checkpoint['sd']


def digests():
    return {str(s):sha256((ROOT/'pesos'/f'nivel-{s}.pt').read_bytes()).hexdigest() for s in SEEDS}


@torch.inference_mode()
def predict(z,mask):
    x = torch.from_numpy(features(z,mask))
    batches = []
    for seed in SEEDS:
        net,mu,sd = network(seed)
        v = ((x-mu)/sd).clamp(-6.,6.)
        level,scale,passed,zero = net(v)
        batches.append(torch.stack(((level.clamp(-6.,0.).exp()-.015).clamp(0.,1.),
                        scale.exp(),passed.sigmoid(),zero.sigmoid()),-1))
    a = torch.stack(batches)
    return torch.cat((a.mean(0),a.std(0)[:,:,:1]),-1).numpy()


def infer(grids):
    if not len(grids):
        return np.zeros((0,len(AXIS),5),'f')
    return predict(optics(grids),grids[:,:,-1].copy())
