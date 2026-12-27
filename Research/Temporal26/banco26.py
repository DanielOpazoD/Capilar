"""Contrafactuales cruzados. Separa los tiempos de la sangre, la luz y el movimiento."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
import banco25
from fisica import remaining

SPLITS = {'aprender':(26031,288),'piloto':(26032,24),'calibrar':(26033,96),
          'prueba':(26034,72),'externo':(26035,48)}
SETTINGS = ('fija','auto','calida','desconocida')
OLD_POSE = banco25.pose
OLD_LAYERS = banco25.surface


def scenes(split):
    seed,n = SPLITS[split]
    rng = np.random.default_rng(seed)
    times = np.linspace(.85,7.55,n)+rng.uniform(-.06,.06,n)
    rng.shuffle(times)
    cameras = np.resize(SETTINGS,n)
    rng.shuffle(cameras)
    for i,time in enumerate(times):
        # Tiempos alternos disjuntos para la misma escena, sin identificar la serie
        # por un único T90 de brillo ni por el ritmo del movimiento.
        other = float(rng.uniform(4.9,7.65) if time<3.9 else rng.uniform(.85,2.7))
        fast,slow = float(rng.uniform(.65,2.)),float(rng.uniform(5.8,8.6))
        if split in ('prueba','piloto','calibrar'):
            fast,slow = 1.1,7.2
        shape = float(rng.choice([0.,.85,1.,1.65])) if split!='externo' else float(rng.uniform(.68,1.9))
        cfg = dict(seed=int(rng.integers(1,2**31)),yaw=float(rng.uniform(-37,37)),
                   pitch=float(rng.uniform(-11,11)),roll=float(rng.uniform(-6,6)),
                   pigment=float(rng.uniform(.02,.205)),sat=float(rng.uniform(.76,.99)),
                   neighbor=bool(rng.integers(2)),glove=bool(rng.integers(2)),shape=shape,
                   fps=int(rng.choice([20,24,30])))
        source = dict(level=float(rng.uniform(.17,.65)),x=float(rng.uniform(-.52,.52)),
                   y=float(rng.uniform(-.46,.12)),rough=float(rng.uniform(.10,.225)),
                   release=int(rng.integers(54,69)),phase=float(rng.uniform(-3,3)),
                   tint=float(rng.uniform(-.1,.1)),wash=float(rng.uniform(-.145,.145)),
                   shift=float(rng.uniform(.75,2.7)),turn=float(rng.uniform(4,12)))
        meta = dict(group=i,source=source,camera=str(cameras[i]),moving=True,
                    alternate=bool(rng.integers(2)),stress=split=='externo',
                    rate=float(rng.uniform(.76,1.28)),strength=float(rng.uniform(.7,1.) if split in ('aprender','externo') else 1.))
        variants = [('limpio',time,None),('rapido',time,fast),('lento',time,slow),('igual',time,time),
                    ('mixto',time,slow),('otroRapido',other,fast),('otroLento',other,slow),
                    ('nuloRapido',time,fast),('nuloLento',time,slow),('nuloMixto',time,slow)]
        if split=='aprender':
            # Rectángulo T90 × brillo + quinto caso independiente.
            fifth = variants[int(rng.choice([0,4,7,8,9]))]
            variants = [variants[j] for j in (1,2,5,6)]+[fifth]
        elif split=='calibrar':
            variants = [variants[int(rng.integers(5))]]
        for name,duration,shine in variants:
            key = sha256(f't26/{seed}/{i}/{name}'.encode()).hexdigest()[:20]
            yield dict(meta,key=key,variant=name,cfg=dict(cfg,t90=float(duration)),
                       control=name.startswith('nulo'),gloss=None if shine is None else float(shine))


def motion(t,row):
    u = max(0.,t)
    v = u*row['rate']
    if row['stress']:
        v += .19*np.sin(3.73*u)
    center,rot = OLD_POSE(v,row)
    if row['stress']:
        center += np.array([1.,-.48,.4])*np.exp(-((u-2.73)/.81)**2)
    return center,rot


def layers(scene,row,t):
    values,xy = OLD_LAYERS(scene,row,t)
    if row['stress']:
        # Fuente secundaria de color distinto con peso espacial variable.
        values[5] *= np.array([.79,1.,1.2],dtype='f')
    return values,xy


def envelope(t,row):
    u = max(0.,t)
    c = row['cfg']
    b = 0. if row['control'] else row['strength']*float(remaining(u,c['t90'],c['shape']))
    d = row['gloss']
    if d is None:
        return b,0.,0.
    if row['variant'].lower().endswith('mixto'):
        return b,1/(1+9*(u/d)**1.72),10**(-(u/3.4)**1.6)+.24*np.exp(-((u-3.85)/.64)**2)
    g = (1+9*(u/d)**1.35)**-1 if row['stress'] else 10**(-u/d)
    return b,g,0.


def render(job):
    # El renderizador de 25 delega la luz y la pose en funciones de módulo.
    # Las sustituciones solo existen en el proceso trabajador durante este grupo.
    original = banco25.envelopes,banco25.pose,banco25.surface
    banco25.envelopes,banco25.pose,banco25.surface = envelope,motion,layers
    try:
        return banco25.render_group(job)
    finally:
        banco25.envelopes,banco25.pose,banco25.surface = original


def generate(root,split):
    clips = root/split/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    groups = {}
    for row in scenes(split):
        groups.setdefault(row['group'],[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as file:
        for group in pool.map(render,((clips,g) for g in groups.values())):
            for r in group:
                print(json.dumps(r),file=file,flush=True)


if __name__=='__main__':
    generate(Path(sys.argv[1]),sys.argv[2])
