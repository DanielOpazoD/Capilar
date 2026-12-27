"""Instantes cerrados desde el inicio del archivo. El resto del video no entra al registro."""
from pathlib import Path
import numpy as np
from observar38 import decode,observe,AXIS
from inferir37 import initial_frame

ROOT = Path(__file__).resolve().parents[2]/'build/r39'
TICKS = tuple(range(7,40,2))


def prefixes(t,im,precise):
    for tick in TICKS:
        if t[-1]+1.e-7<tick:
            return
        n = np.searchsorted(t,tick+1.e-7,side='right')
        meta,x = observe(t[:n],im[:n],precise[:n])
        yield tick,meta,x


def recorded(path):
    t,im,precise = decode(path)
    return initial_frame(path), prefixes(t,im,precise)
