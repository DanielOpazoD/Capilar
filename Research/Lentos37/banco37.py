"""Manos nuevas, controles pareados y truncamiento del MP4 antes de todo seguimiento."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time

import numpy as np
from scipy.optimize import brentq
import torch

from observar36 import decode, observe
from simular35 import Moving, design as prior
from simular33 import deficit

ROOT = Path(__file__).resolve().parents[2] / 'build/r37'
BANKS = {'desarrollo': (920001, 120), 'examen': (930001, 240), 'tension': (940001, 96)}
BANKS.update(mesetaDev=(950001, 48), mesetaTest=(960001, 96))
EXTRA = (1., 3., 4.5)


def seeds(bank):
    start, n = BANKS[bank]
    return range(start, start + n)


def curve(t, r):
    u = np.maximum(0., np.asarray(t))
    if r['kind'] == 'incompleto':
        return r['floor'] + (1. - r['floor']) * 10.**(-u / r['tempo'])
    if r['T'] and r['mixed']:
        a = u / r['T']
        return .35 * 10.**(-(a**.9)) + .65 * 10.**(-(a**1.6))
    return deficit(t, r)


class Scene(Moving):
    def profile(self, t, r):
        return curve(t, r)


def spec(bank, seed):
    assert seed in seeds(bank)
    j = seed - BANKS[bank][0]
    g = np.random.default_rng([37061, seed])
    test = bank != 'desarrollo'
    base = next(prior(seed, 'examen' if test else 'forma'))
    intense = bool(g.random() < .25 or bank == 'tension')
    if intense:
        base.update(sweep=g.uniform(.12, .40), peak=g.uniform(.1, 2.5),
                    tint=g.uniform(.81, 1.19, 3).tolist())
    elif j % 7 == 0:
        base.update(spot=0., sweep=0.)
    for slot in range(1 + int(j % 4 == 0 and bank in ('desarrollo', 'examen'))):
        lo = 6. + 2. * (j % 3)
        t = float(g.uniform(1., 6.) if slot else g.uniform(lo, lo + 2.))
        mixed = bool(test and g.random() < .25)
        common = bool(not mixed and g.random() < .45 and
                      .50 < (t-base['knot'])/(base['pivot']-base['knot']) < 1.75)
        r = dict(base, T=t, slot=slot, kind='positivo', intense=intense, common=common,
                 neighbor=bool(g.integers(2)), shape=float(g.uniform(.75, 1.75) if g.random() < .8 else 0.),
                 mixed=mixed, noise=370000000 + 2*seed + slot, replica=False)
        r['spot'] *= 1.6
        if bank.startswith('meseta'):
            r.update(tempo=g.uniform(3., 6.), floor=g.uniform(.14, .30),
                     neighbor=bool(g.integers(2)), common=False)
            stops = {'fijo_'+str(b): b for b in (12, 16, 20)}
            kinds = ['incompleto', 'control']
        elif bank == 'tension':
            r.update(tempo=g.uniform(5., 13.), floor=g.uniform(.13, .35),
                     neighbor=True, common=False, T=g.uniform(12.2, 19.))
            stops = {'fijo_'+str(b): b for b in (6, 9, 12)}
            kinds = ['muyLento', 'incompleto', 'control']
        else:
            t99 = brentq(lambda v: float(curve(v, r))-.01, t, 90.)
            r.update(t99=t99)
            stops = {'antes': t-.50, 'azar': g.uniform(4., 18.), 'fijo': 12.}
            for name, at in [('t90', t), ('t99', t99)]:
                stops.update({f'{name}_{d:g}': at+d for d in EXTRA})
            kinds = ['positivo', 'control']
        fps = r['fps']
        counts = {k: round(r['start']*fps) + int(np.floor(v*fps+1.e-7))+1 for k,v in stops.items()}
        size = min(max(counts.values()), 40*fps)
        r.update(counts=counts, length=(size-round(r['start']*fps))/fps)
        for kind in kinds:
            key = sha256(f'cap37/{bank}/{seed}/{slot}/{kind}'.encode()).hexdigest()[:24]
            pos = kind in ('positivo', 'muyLento')
            yield dict(r, key=key, kind=kind, T=r['T'] if pos else None,
                       t99=r.get('t99') if pos else None)


def one(job):
    bank, seed = job
    dst = ROOT / bank / f'{seed}.npz'
    if dst.is_file():
        return
    torch.set_num_threads(1)
    rows = list(spec(bank, seed))
    scene, mats, items, files = Scene(rows[0]), [], [], []
    for params in rows:
        r = scene.render(params, dst.parent/'clips')
        files.append(r)
        t, im, precise = decode(dst.parent/'clips'/(r['key']+'.mp4'))
        assert len(t) == min(max(r['counts'].values()), 40*r['fps'])
        assert np.max(abs(t-np.arange(len(t))/r['fps'])) < .001
        for label, n in r['counts'].items():
            meta, x = (observe(t[:n], im[:n], precise[:n]) if n <= len(t)
                       else (dict(reason='límite 40 s'), None))
            items.append(dict(group=seed, label=label, key=r['key'], T=r['T'] or 0.,
                              rest=r['t99'] or 0., start=r['start'], duration=(n-1)/r['fps']-r['start'],
                              kind=r['kind'], slot=r['slot'], mixed=r['mixed'], glove=r['glove'],
                              fingers=r['n'], neighbor=r['neighbor'], intense=r['intense'], **meta))
            if x is not None:
                mats.append(x)
        del im, precise
    with dst.with_suffix('.part').open('wb') as f:
        np.savez(f, records=json.dumps(items, allow_nan=False), scenes=json.dumps(files, allow_nan=False),
                 matrices=np.stack(mats) if mats else np.empty((0, 106, 265), 'f'))
    dst.with_suffix('.part').replace(dst)


def stream(bank, wait=False):
    for seed in seeds(bank):
        path = ROOT/bank/f'{seed}.npz'
        if wait:
            start = time.monotonic()
            while not path.is_file():
                if time.monotonic()-start > 1200:
                    raise TimeoutError(path)
                time.sleep(2.)
        with np.load(path) as f:
            entries, mats = json.loads(str(f['records'])), iter(f['matrices'])
        for item in entries:
            yield item, next(mats) if not item['reason'] else None
        assert next(mats, None) is None


if __name__ == '__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU', '9'))) as pool:
        for name in sys.argv[1:]:
            (ROOT/name/'clips').mkdir(exist_ok=True, parents=True)
            start = time.monotonic()
            for i, _ in enumerate(pool.map(one, [(name, s) for s in seeds(name)]), 1):
                if i % 6 == 0:
                    print(name, i, round(time.monotonic()-start, 2), flush=True)
