"""Índice del centro de contacto. El verde y el rojo pertenecen al mismo instante."""
import numpy as np
from representacion40 import CORE


def color(x):
    rgb = x[...,:75].reshape(*x.shape[:-1],25,3)[...,CORE,:].clip(.025,.99)
    return np.median(np.log(rgb[...,1])-np.log(rgb[...,0]),axis=-1)


def latest(x):
    return float(np.median(color(x[x[:,-1]>.5])[-5:]))
