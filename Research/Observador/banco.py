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


def design(rng):
    tasks, groups = {}, []

    def add(site, look, t90):
        ident = '%024x' % rng.getrandbits(96)
        assert ident not in tasks
        tasks[ident] = dict(index=len(tasks), seed=rng.getrandbits(53), site=site, look=look,
                            t90=t90, rest=rng.uniform(1.25, 2.05), post=rng.uniform(12, 16),
                            family=rng.choice(['simple', 'simple', 'mixta', 'potencia']),
                            light=rng.choice(['fija'] * 5 + ['balance', 'exposicion']),
                            patchy=rng.random() < .3)
        return ident

    controls = list(CONTROLS)*2
    rng.shuffle(controls)
    for _ in range(5):
        sites = list(SITES)*2
        rng.shuffle(sites)
        durations = [rng.uniform(a, b) for a, b in
                     [(0.65, 1.5), (1.5, 2.5), (2.5, 3), (3, 3.5), (3.5, 4.5), (4.5, 6)]*3]
        rng.shuffle(durations)
        definitions = list(zip(sites, durations)) + [(controls.pop(), None) for _ in range(2)]
        rng.shuffle(definitions)
        for half in [definitions[:10], definitions[10:]]:
            looks = list(LOOKS)
            rng.shuffle(looks)
            groups.append([add(s, look, t) for (s, t), look in zip(half, looks)])
    practices = [[add(s, look, rng.uniform(1, 4)) for s, look in
                  [('basal', 'sin_guante'), ('tres_dedos', 'azul')]] for _ in range(2)]
    blocks = []
    # Intercambiar en la segunda sesión los métodos conservando gran distancia entre pases.
    orders = [list(range(10)), [2, 3, 0, 1, 6, 7, 4, 5, 8, 9]]
    repeated = set()
    for session, order in enumerate(orders):
        for i, gi in enumerate(order):
            method = ['mental', 'reloj'][(gi+session) % 2]
            clips = groups[gi].copy()
            if i >= 6:
                pool = [v for v in groups[order[i-6]] if v not in repeated and tasks[v]['t90']]
                extra = rng.sample(pool, 3 if i < 8 else 2)
                repeated.update(extra)
                clips.extend(extra)
            rng.shuffle(clips)
            if session == 0 and i < 2:
                blocks.append(dict(method=method, session=1, block=0, clips=practices[i]))
            blocks.append(dict(method=method, session=session+1, block=i+1, clips=clips))
    return tasks, blocks


def render(arg):
    folder, ident, v = arg
    effect = Experiment(v['seed'], v['family'], v['light'], False, v['patchy'])
    effect.encoding = lambda hz, _: ['-crf', '12', '-g', str(max(1, hz//2))]
    r = manos.render((str(folder), v['index'], v['site'], v['seed'], v['look'], False),
                     duration=v['t90'], tail=0, stress=effect, recording=v['post'], rest_time=v['rest'])
    src, dest = folder/(r['id']+'.mp4'), folder/(ident+'.mp4')
    src.rename(dest)
    first = math.ceil(r['release']*r['fps'])/r['fps']
    ref = r['t90']-(first-r['release']) if r['expected'] else None
    if ref is not None:
        assert abs(ref-(r['t90']-(1-effect.phase)/r['fps'])) < 1e-10
    return ident, dict(truth=ref, hz=r['fps'], glove=v['look']!='sin_guante',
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
    labels, hashes = {}, {}
    with ProcessPoolExecutor(jobs) as pool:
        for ident, label, sha in pool.map(render, [(clips, k, v) for k, v in tasks.items()]):
            labels[ident], hashes[ident] = label, sha
    assert len(hashes) == len(set(hashes.values())) == 104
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
    write(d/'pack'/'programa.json', dict(pilot=pilot, blocks=blocks, hashes=hashes,
          commit=REV, plan=digest(d/'plan.json'), answers=digest(d/'respuestas.json')))
    print('Predicciones cerradas antes de la primera respuesta.', flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
