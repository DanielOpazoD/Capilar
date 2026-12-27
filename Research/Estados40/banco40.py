"""Nuevas manos y pares con un tramo indistinguible antes de una segunda recuperación."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq
from banco38 import Long,curve as original,prior
from observar39 import save

ROOT = Path(__file__).resolve().parents[2]/'build/r40'
SETS = {'examen':range(1210001,1210161),'dificil':range(1220001,1220081),
        'pares':range(1230001,1230033),'escuela':range(1240001,1240161)}
TEST = ('examen','dificil','pares')


def curve(t,r):
    if not r.get('pause'):
        return original(t,r)
    u = np.maximum(0.,np.asarray(t))
    # Descenso suave, pausa verdadera. Ambas ramas son idénticas hasta resume.
    f = np.minimum(1.,u/r['pause'])
    debt = r['floor']+(1-r['floor'])*(1-f)**2
    if r['kind']=='reanudado':
        debt = debt*10.**(-np.maximum(0.,u-r['resume'])/r['tempo'])
    return debt


class Movie(Long):
    def profile(self,t,r):
        return curve(t,r)


def specs(name,seed):
    assert seed in SETS[name]
    learn = name=='escuela'
    i = seed-SETS[name].start
    g = np.random.default_rng([409113,seed])
    u = g.uniform
    base = next(prior(seed,'forma' if learn else 'examen'))
    if learn:
        base.update(width=int(g.choice([108,144])),fps=int(g.choice([20,24])))
    fps = base['fps']
    start = round(u(3.25,5.45)*fps)/fps
    intense = name=='dificil' or g.random()<.30
    if intense:
        base.update(sweep=u(.12,.40),peak=u(.1,4.),tint=u(.8,1.2,3).tolist())
    base['spot'] *= 1.5
    times = [10+2*(i%4)+u(.001,1.999)]
    if name=='dificil':
        times = [u(18.,26.)]
    elif learn:
        times = [u(.9,9.99) if i%4==0 else u(10.,24.)]
    elif name=='examen' and i%8 in (0,2,5,7):
        times.append(u(8.01,9.99) if i%8 in (0,5) else u(.9,7.99))
    for slot,t in enumerate(times):
        knot,pivot = u(3.4,5.6),u(9.,16.)
        mixed = bool(g.random()<.45)
        common = bool(not mixed and g.random()<.38 and .58<(t-knot)/(pivot-knot)<1.61)
        r = dict(base,seed=seed,start=start,length=40.-start,slot=slot,T=t,
                 shape=u(.71,1.85) if g.random()<.87 else 0.,common=common,mixed=mixed,
                 knot=knot,pivot=pivot,fast=u(1.45,2.1),slow=u(.61,1.04),fraction=u(.18,.78),
                 kind='positivo',intense=bool(intense),neighbor=bool(g.integers(2) or name=='dificil'),
                 floor=u(.115,.31),tempo=u(4.,11.),noise=410000000+seed*2+slot,replica=False)
        if name=='pares' or (learn and i%5==0):
            pause = u(5.,10.)
            r.update(pause=pause,resume=pause+u(4.,9.),tempo=u(4.,8.),floor=u(.125,.27))
            t = r['resume']+r['tempo']*np.log10(r['floor']/.1)
            kinds = ['reanudado','incompleto']
        elif name=='dificil':
            kinds = ['lento','control','incompleto']
        elif learn:
            kinds = ['positivo','incompleto' if i%2==0 else 'control']
        else:
            kinds = ['positivo'] if slot else ['positivo','control']
        for kind in kinds:
            key = sha256(f'cap40/{name}/{seed}/{slot}/{kind}'.encode()).hexdigest()[:24]
            pos = kind in ('positivo','lento','reanudado')
            row = dict(r,key=key,kind=kind,T=t if pos else None)
            if pos:
                assert abs(curve(t,row)-.1)<1.e-6
                row['rest'] = brentq(lambda s:float(curve(s,row))-.01,t,180.)
            else:
                row['rest'] = None
                assert curve(40.,row)>.1 if kind=='incompleto' else curve(0.,row)==0.
            yield row


def render(name,seed):
    base = ROOT/name
    path = base/f'{seed}.json'
    if not path.exists():
        group = list(specs(name,seed))
        scene = Movie(group[0])
        save(path,[scene.render(r,base/'clips') for r in group])
    return json.loads(path.read_text())


def frames(name):
    for seed in SETS[name]:
        yield from json.loads((ROOT/name/f'{seed}.json').read_text())
