"""Calibrar la banda en la serie independiente del ajuste del reloj B."""
import numpy as np
from banco45 import ROOT
from sellar45 import read
from pausa45 import event
from incertidumbre41 import quantile_by_hand


def run():
    dest = ROOT/'pausa.npz'
    if dest.exists():
        raise FileExistsError(dest)
    with np.load(ROOT/'modeloB_optica.npz',allow_pickle=False) as f:
        m = dict(f)
    scores = []
    for s in read('calibracion'):
        for mode in ('45B','45C'):
            r = s['r']
            e = event(s['original'],s['views'],m,mode)
            if e and 'raw' in e and r['T'] and e['at']>=r['start']+r['T']:
                scores.append((r['seed'],abs(e['t90']-r['T'])/e['spread']))
    f = quantile_by_hand(scores)
    m.update(f)
    print(f)
    np.savez(dest,**m)


if __name__=='__main__':
    run()
