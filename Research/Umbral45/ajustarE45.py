"""El reloj final solo se ajusta con videos de detención con un T90 observable."""
from pathlib import Path
import json
import numpy as np
from banco45 import ROOT
from ajustarB45 import train
from entradas45 import prior_seq
from politica45 import observations
from resumen45 import dataset
from consenso45 import candidate,time_event
from incertidumbre41 import quantile_by_hand


def prior_examples():
    for name in ('brusca','gradual'):
        for r in dataset(name):
            if r['group'] not in ('parcial','frontera'):
                continue
            inp = json.loads((ROOT/name/'entradas'/(r['key']+'.json')).read_text())
            yield dict(r=r,views=observations(prior_seq(name,r),inp))


def run():
    path = ROOT/'consenso.npz'
    if path.exists():
        raise FileExistsError(path)
    base = json.loads((ROOT/'cursoE.json').read_text())
    # Retirar una de cada tres manos del ajuste para describir el error.
    scale = [r for r in base if r['r']['seed']%3==0]
    fit = [r for r in base if r['r']['seed']%3!=0]+list(prior_examples())
    assert {r['r']['seed'] for r in fit}.isdisjoint({r['r']['seed'] for r in scale})
    weights = train(fit)
    scores = []
    for sample in scale:
        r = sample['r']
        e,v = candidate(sample['original'],sample['views'],sample['flags'])
        if e and r['T'] and e['at']>=r['start']+r['T']:
            x = time_event(e,v,sample['views'],weights)
            if x and 'raw' in x:
                scores.append((r['seed'],abs(x['t90']-r['T'])/x['spread']))
    band = quantile_by_hand(scores)
    print(len(fit),len(scale),band)
    weights.update(band)
    np.savez(path,**weights)


if __name__=='__main__':
    run()
