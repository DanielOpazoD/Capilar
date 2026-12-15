"""Comprobación móvil en Mac, con un lote nuevo y el plan general del simulador."""
from pathlib import Path
import csv
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from Research.Factores15.escenas import generate, plan, require
from Research.Sesgo13.evaluar import outside

NAME = 'iphone01'
SEED = 3551000041


def create():
    tasks = [(NAME, i, t) for _, i, t in plan('prueba', SEED)]
    generate(NAME, tasks)


def read_group(args):
    tool, paths = args
    stream = subprocess.run([tool, *paths], check=True, text=True, stdout=subprocess.PIPE)
    results = [json.loads(line) for line in stream.stdout.splitlines()]
    require([r['id'] for r in results] == [p.stem for p in paths], 'Lote incompleto')
    return results


def measure(tool):
    planned = plan('prueba', SEED)
    with Path('build', NAME+'.csv').open() as f:
        labels = list(csv.DictReader(f))
    require(len(labels) == len(planned) == 800, 'Cantidad de videos')
    require(len({r['seed'] for r in labels}) == 800, 'Semilla repetida')
    for row, (_, i, t) in zip(labels, planned):
        require(row['id'] == f'{i:04d}' and int(row['seed']) == t.seed and row['registro'] == t.kind
                and row['scene'] == t.site and row['operator'] == t.operator and
                float(row['t90'] or 0) == t.duration, 'Identidad de escena')
    videos = [Path('build', NAME, r['id']+'.mp4') for r in labels]
    jobs = [(tool, videos[i:i+20]) for i in range(0, len(videos), 20)]
    with ThreadPoolExecutor(int(os.environ.get('THREADS', '5'))) as pool:
        rows = [r for block in pool.map(read_group, jobs) for r in block]
    with Path(NAME+'.jsonl').open('x') as f:
        for row in rows:
            print(json.dumps(row, sort_keys=True), file=f)
    summarize(labels, rows)


def summarize(labels, rows):
    require(len(rows) == len(labels) and [r['id'] for r in rows] == [r['id'] for r in labels], 'Correspondencia')
    require(any('t90' in r for r in rows), 'Sin lecturas, comprobar modelos y decodificación')
    for r in rows:
        if 't90' in r:
            veto = bool(r['point'] and (r.get('learnedLight') or (r['glare'] and r['compensated'])))
            require(veto == r['blocked'], 'La regla de presentación cambió')
    scenes = {'vecino', 'tres_dedos', 'doble_campo', 'dedo_derecha'}
    groups = [('completo', 'total', lambda l: True), ('control', 'total', lambda l: True),
              ('corte', 'total', lambda l: True),
              ('completo', 'con guante', lambda l: l['operator'] != 'sin_guante'),
              ('completo', 'sin guante', lambda l: l['operator'] == 'sin_guante'),
              ('completo', 'varios dedos', lambda l: l['scene'] in scenes)]
    for kind, group, within in groups:
        pairs = [(l,r) for l,r in zip(labels,rows) if l['registro'] == kind and within(l)]
        for mobile in (False, True):
            readings = [(l,r) for l,r in pairs if 't90' in r and not (mobile and r['blocked'])]
            points = [(l,r) for l,r in readings if r['point']]
            stats = dict(tipo=kind, grupo=group, presentacion='iPhone' if mobile else 'Mac', videos=len(pairs),
                         lecturas=len(readings), cifras=len(points), intervalos=len(readings)-len(points))
            if kind == 'completo':
                def target(l):
                    fps = float(l['fps'])
                    return float(l['t90']) + float(l['release']) - math.ceil(float(l['release'])*fps)/fps
                stats['en_margen'] = sum(not outside(r['t90'], target(l)) for l,r in points)
            print(json.dumps(stats, sort_keys=True))


if __name__ == '__main__':
    if sys.argv[1:] == ['generar']:
        create()
    else:
        measure(sys.argv[1])
