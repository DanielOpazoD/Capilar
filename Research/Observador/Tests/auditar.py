"""Auditoría técnica ciega. No filtra escenas por el rendimiento de Capilar."""
import json
import random
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fractions import Fraction
from collections import defaultdict
import math
import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banco import design, digest, REV


def calendario(tasks, blocks):
    assert len(tasks) == 100 and len(blocks) == 11
    seen = defaultdict(list)
    for i, b in enumerate(blocks, 1):
        assert set(b.keys()) == {'block', 'clips'} and b['block'] == i
        assert len(set(b['clips'])) == len(b['clips']) == 10
        nuevos = [tasks[k]['t90'] or 0 for k in b['clips'] if k not in seen]
        assert min(nuevos) < 5 and max(nuevos) >= 8.1
        assert sum(t >= 5.1 for t in nuevos) >= 2
        for key in b['clips']:
            seen[key].append(i)
    assert tasks.keys() == seen.keys()
    assert sum(tasks[k]['t90'] is not None for k in seen) == 90
    assert sum((tasks[k]['t90'] or 0) >= 5.1 for k in seen) == 30
    assert sum(len(v) == 2 for v in seen.values()) == 10
    for key, rows in seen.items():
        if len(rows) > 1:
            assert len(rows) == 2 and rows[1]-rows[0] >= 5 and tasks[key]['t90']
        assert tasks[key]['post'] >= 19
    assert sum(t['look'] == 'sin_guante' for t in tasks.values()) == 50


def color(path, label, box):
    # Auditoría descriptiva, independiente del motor. Se sigue la geometría del
    # simulador sobre el MP4 decodificado y se compara el cociente verde/rojo.
    cap = cv2.VideoCapture(str(path))
    try:
        signals = [[], [], []]
        j = 0
        while cap.grab():
            t = j / label['hz'] - box['release']
            j += 1
            window = 0 if 0.7 < t < 1 else 1 if 3 < t < 3.5 else 2 if 17 < t < 18 else None
            if window is None:
                continue
            ok, frame = cap.retrieve()
            assert ok
            move = 1 - math.exp(-1.5*t)
            cx = round(box['x'] + move*box['speed'])
            cy = round(box['y'] + move*box['speedY'] + .15*box['r'])
            half = round(.26*box['r'])
            roi = frame[cy-half:cy+half+1, cx-half:cx+half+1]
            _, green, red = roi.mean(axis=(0, 1))
            signals[window].append(float(green / red))
        assert all(signals)
        a, b, c = map(np.median, signals)
        return bool(a > b > c)
    finally:
        cap.release()


def verificar(item):
    k, checksum = item
    path = folder/'pack/clips'/(k+'.mp4')
    assert digest(path) == checksum
    label = labels[k]
    proc = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_frames',
                           '-show_entries', 'stream=codec_type,time_base:frame=best_effort_timestamp',
                           '-of', 'json', path], capture_output=True, check=True)
    assert not proc.stderr
    meta = json.loads(proc.stdout)
    assert len(meta['streams']) == 1 and meta['streams'][0]['codec_type'] == 'video'
    ticks = [f['best_effort_timestamp'] for f in meta['frames']]
    unit = Fraction(meta['streams'][0]['time_base'])*label['hz']
    assert all(t*unit == j for j, t in enumerate(ticks))
    t = source['tasks'][k]
    assert len(ticks) == math.ceil((geometry[k]['release']+t['post'])*label['hz'])
    if label['truth'] is not None:
        assert ticks[-1]*unit/label['hz'] - label['onset'] - label['truth'] >= 8
        assert abs(label['truth'] + label['onset'] - geometry[k]['release'] - t['t90']) < 1e-7
        if label['truth'] >= 5:
            return color(path, label, geometry[k])
    return None


if __name__ == '__main__':
    for seed in range(200):
        calendario(*design(random.Random(seed)))
    folder = Path(sys.argv[1])
    p = json.loads((folder/'pack/programa.json').read_text())
    source = json.loads((folder/'plan.json').read_text())
    labels = json.loads((folder/'respuestas.json').read_text())
    geometry = json.loads((folder/'geometria.json').read_text())
    assert p['version'] == 2 and p['plan'] == digest(folder/'plan.json') and p['commit'] == REV
    assert p['hashes'].keys() == source['tasks'].keys() == geometry.keys() == labels.keys()
    assert source['protocol'] == digest(Path(__file__).resolve().parents[1]/'Protocolo.md')
    assert source['binary'] == digest(folder.parent/'fijo/build/Pulp.app/Contents/MacOS/Pulp')
    assert p['answers'] == digest(folder/'respuestas.json') and p['blocks'] == source['blocks']
    calendario(source['tasks'], p['blocks'])
    with ThreadPoolExecutor(4) as pool:
        changes = [x for x in pool.map(verificar, p['hashes'].items()) if x is not None]
    assert len(changes) == 30
    print('OK · 200 sorteos, bloques, huellas, cadencia de todos los cuadros y margen de recuperación.')
    print('Control descriptivo de los MP4 lentos · cambio cromático sostenido en tres ventanas', sum(changes), '/', len(changes))
