"""Genera un banco local nuevo, sin seleccionar vídeos según el resultado del motor."""
import hashlib
import json
import math
import os
from pathlib import Path
import random
import secrets
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from Research.Seguimiento.escenas import Experiment, manos

REV = '94be6d8e5c4463eaa547c0abd09f5b0179a6667d'
SITES = ('basal', 'textura', 'oscuro', 'retirada_gradual', 'tres_dedos',
         'dedo_derecha', 'vecino', 'doble_campo', 'basal')
CONTROLS = ('sin_palidez', 'otro_dedo', 'flash_color', 'vecino_cambia', 'luz_puntual')
LOOKS = ('sin_guante',)*5 + ('azul', 'azul', 'gris', 'negro', 'blanco')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False))


class Escena(Experiment):
    def prepare(self, lag, gain, x, y, positive):
        lag, gain = super().prepare(lag, gain, x, y, positive)
        # La misma regla de contraste para todas las duraciones y los destellos.
        peak = float(gain[:, :, 1].max())
        if 0 < peak < 25:
            gain *= 25 / peak
        return lag, gain


def design(rng):
    tasks = {}
    ranges = [(0.7, 1.5), (1.5, 2.5), (2.5, 3), (3, 3.5), (3.5, 4.2),
              (4.2, 5), (5.15, 7.95), (8.1, 9.3), (9.3, 10.5)]
    controls = list(CONTROLS)*2
    rng.shuffle(controls)
    for _ in range(10):
        sites, looks = list(SITES), list(LOOKS)
        rng.shuffle(sites)
        rng.shuffle(looks)
        cases = [(sites.pop(), rng.uniform(*interval)) for interval in ranges]
        cases.append((controls.pop(), None))
        for site, t90 in cases:
            ident = '%024x' % rng.getrandbits(96)
            assert ident not in tasks
            tasks[ident] = dict(index=len(tasks), seed=rng.getrandbits(53), site=site, look=looks.pop(),
                                t90=t90, rest=rng.uniform(1.25, 2.05), post=rng.uniform(19, 23),
                                family=rng.choice(['simple'] * 3 + ['potencia']),
                                light=rng.choice(['fija'] * 5 + ['balance', 'exposicion']),
                                patchy=rng.random() < .3)

    def seconds(k):
        return tasks[k]['t90'] or 0

    def shuffled(collection):
        values = list(collection)
        rng.shuffle(values)
        return values

    # Casos de ambos extremos en cada bloque. El orden no se muestra al lector.
    long = shuffled(k for k in tasks if seconds(k) >= 8)
    groups = [[long.pop()] for _ in range(11)]
    slow = shuffled(long + [k for k in tasks if 5 <= seconds(k) < 8])
    short = shuffled(k for k in tasks if 0 < seconds(k) < 5)
    for group in groups:
        group.extend([slow.pop(), short.pop()])
    for i in shuffled(range(11))[:len(slow)]:
        groups[i].append(slow.pop())
    rest = shuffled(short + [k for k in tasks if not seconds(k)])
    blocks = []
    for i, group in enumerate(groups):
        if 5 <= i < 10:
            prior = groups[i-5]
            group.append(rng.choice([k for k in prior if seconds(k) >= 5]))
            group.append(rng.choice([k for k in prior if 0 < seconds(k) < 5]))
        while len(group) < 10:
            group.append(rest.pop())
        rng.shuffle(group)
        blocks.append(dict(block=i+1, clips=group))
    assert not rest and not slow
    return tasks, blocks


def render(arg):
    folder, ident, v = arg
    effect = Escena(v['seed'], v['family'], v['light'], False, v['patchy'])
    effect.shape = max(1.2, effect.shape)
    assert abs(effect.recovery(1) - 0.1) < 1e-8
    effect.encoding = lambda hz, _: ['-crf', '12', '-g', str(max(1, hz//2))]
    r = manos.render((str(folder), v['index'], v['site'], v['seed'], v['look'], False),
                     duration=v['t90'], tail=0, stress=effect, recording=v['post'], rest_time=v['rest'])
    src, dest = folder/(r['id']+'.mp4'), folder/(ident+'.mp4')
    src.rename(dest)
    first = math.ceil(r['release']*r['fps'])/r['fps']
    ref = r['t90']-(first-r['release']) if r['expected'] else None
    if ref is not None:
        assert abs(ref-(r['t90']-(1-effect.phase)/r['fps'])) < 1e-10
    geometry = {k: r[k] for k in ('x', 'y', 'r', 'speed', 'speedY', 'release')}
    return ident, geometry, dict(truth=ref, hz=r['fps'], glove=v['look']!='sin_guante',
                       scene=r['scene'], onset=first), digest(dest)


def predict(arg):
    exe, paths = arg
    env = {k: v for k, v in os.environ.items() if not k.startswith('CAPILAR_') and k != 'EXPORT'}
    rows = subprocess.check_output([exe, *paths], env=env, text=True).splitlines()
    return [json.loads(row) for row in rows]


def main(d):
    os.umask(0o077)
    assert (ROOT/'build') in d.parents
    exe = d.parent/'fijo/build/Pulp.app/Contents/MacOS/Pulp'
    assert exe.is_file()
    jobs = int(os.environ.get('THREADS', '5'))
    d.mkdir(exist_ok=False)
    clips = d/'pack'/'clips'
    clips.mkdir(parents=True)
    seed = secrets.randbits(128)
    tasks, blocks = design(random.Random(seed))
    pilot = secrets.token_hex(8)
    write(d/'plan.json', dict(pilot=pilot, seed=seed, tasks=tasks, blocks=blocks, rev=REV,
          protocol=digest(Path(__file__).with_name('Protocolo.md')), binary=digest(exe)))
    labels, hashes, geometry = {}, {}, {}
    with ProcessPoolExecutor(jobs) as pool:
        for ident, box, label, sha in pool.map(render, [(clips, k, v) for k, v in tasks.items()]):
            geometry[ident], labels[ident], hashes[ident] = box, label, sha
    assert len(hashes) == len(set(hashes.values())) == 100
    write(d/'geometria.json', geometry)
    print('Vídeos renderizados y huellas verificadas.', flush=True)
    paths = sorted(clips.glob('*.mp4'))
    with ThreadPoolExecutor(min(jobs, 4)) as pool:
        raw = sum(pool.map(predict, [(exe, paths[i:i+8]) for i in range(0, len(paths), 8)]), [])
    assert len(raw) == len(tasks) and {p['id'] for p in raw} == tasks.keys()
    for r in raw:
        if 'seconds' in r:
            assert 0 < r['seconds'] and isinstance(r['point'], bool) and r['lo'] <= r['hi']
            for key in ('seconds', 'point', 'lo', 'hi'):
                labels[r['id']][key] = r[key]
        else:
            assert r['reason']
    write(d/'bench.json', raw)
    write(d/'respuestas.json', labels)
    write(d/'pack'/'programa.json', dict(version=2, pilot=pilot, blocks=blocks, hashes=hashes,
          commit=REV, plan=digest(d/'plan.json'), answers=digest(d/'respuestas.json')))
    print('Predicciones cerradas antes de la primera respuesta.', flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
