"""44C. Fijar también el color de los testigos de falange, entrenar desde cero."""
from contextlib import contextmanager
from functools import lru_cache
import os
from unittest.mock import patch
import numpy as np
import torch
from banco44 import ROOT
import formacion44
import entrenar44
import red44
import optica44
from ventanas44 import windows

BASE = ROOT/'fija'
LOAD_MODEL = red44.model.__wrapped__


def location(kind,seed):
    return BASE/'pesos'/f'{kind}-{seed}.pt'


def constant(value,base,valid):
    # Se conserva el color basal de la falange al anclarse. La red aprende con
    # diferencias dentro del pulpejo y entre sus parches sin seguir la falange.
    return np.zeros((len(value),3),dtype='f')


def packet(z):
    with patch.object(optica44,'robust_ref',constant):
        return optica44.packet(z)


@lru_cache(None)
def load(kind,seed):
    with patch.object(red44,'path',location):
        return LOAD_MODEL(kind,seed)


def hashes():
    with patch.object(red44,'path',location):
        return red44.hashes()


def infer(z,end):
    # El lector de laboratorio ejecuta una inferencia por proceso a la vez.
    # No mezclar modelos en hilos. Las cachés de pesos son independientes.
    with patch.object(red44,'model',load):
        return windows(packet(z),end)


def train():
    torch.set_num_threads(2)
    (BASE/'pesos').mkdir(parents=True,exist_ok=True)
    with patch.object(formacion44,'ROOT',BASE),patch.object(formacion44,'packet',packet):
        if not (BASE/'formacion.npz').exists():
            formacion44.generate()
    device = os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    with np.load(BASE/'formacion.npz',allow_pickle=False) as f:
        data = {k:f[k] for k in f.files}
    with patch.object(entrenar44,'path',location):
        for seed in red44.SEEDS:
            for kind in ('reloj','veto'):
                entrenar44.optimize(kind,data,seed,device)


if __name__=='__main__':
    train()
