"""Banco emparejado. Los archivos para el lector llevan identificadores opacos."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from escena import movie

SETS = {"piloto": (2351, 18), "prueba": (2399, 96)}
T90 = (.9, 1.8, 3., 4., 5.5, 7.5)
VARIANTS = ('base','pigmento','giro','auto','reflejo','conjunto','nuloAuto','nuloConjunto')


def design(split):
    seed, size = SETS[split]
    rng = np.random.default_rng(seed)
    for i in range(size):
        ref = T90[i % len(T90)]
        common = dict(seed=int(rng.integers(2**31)), t90=ref,
                      shape=(1., .85, 1.7, 0.)[(i//6+i)%4],
                      sat=float(rng.uniform(.76,.99)), pitch=float(rng.uniform(-9,9)),
                      roll=float(rng.uniform(-3,3)), neighbor=(i//2)%2==0, glove=(i//3+i//6)%2==0,
                      pigment=float(rng.uniform(.018,.07)), fps=(24,30)[i//6%2], auto=False)
        yaw = float(rng.choice([-1,1])*rng.uniform(19,42))
        mel = float(rng.uniform(.12,.25))
        if split=='prueba':
            # Dentro de cada tiempo, cruzar las cuatro formas con guante y vecino.
            j = i//6
            common.update(shape=(1., .85, 1.7, 0.)[j%4], glove=bool(j&4), neighbor=bool(j&8),
                          fps=(24,30)[(j.bit_count()+i)%2])
        for variant in VARIANTS + (('luz','nuloReflejo') if split=='prueba' else ()):
            cfg = common.copy()
            many = variant in ('conjunto','nuloConjunto')
            if many or variant=='giro':
                cfg.update(yaw=yaw)
            if many or variant=='pigmento':
                cfg.update(pigment=mel)
            cfg.update(flash=many or variant in ('reflejo','nuloReflejo'),
                       lamp=many or variant=='luz' or (split=='piloto' and variant=='reflejo'),
                       auto=many or variant in ('auto','nuloAuto'),
                       control=variant.startswith('nulo'))
            key = sha256(f'opt23.{split}.{i}.{variant}'.encode()).hexdigest()[:16]
            yield dict(key=key, group=i, variant=variant, cfg=cfg)


def generate(item):
    folder, row = item
    path = folder/(row["key"]+".mp4")
    row["xy"] = movie(path, row["cfg"])
    row["hash"] = sha256(path.read_bytes()).hexdigest()
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('split', choices=SETS)
    parser.add_argument('--jobs', type=int, default=6)
    args = parser.parse_args()
    folder = args.folder/args.split
    clips = folder/'clips'
    clips.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(args.jobs) as pool, (folder/'truth.jsonl').open('x') as truth:
        for i, row in enumerate(pool.map(generate, ((clips,r) for r in design(args.split))), 1):
            print(json.dumps(row), file=truth, flush=True)
            if i%48 == 0:
                print(i, flush=True)
