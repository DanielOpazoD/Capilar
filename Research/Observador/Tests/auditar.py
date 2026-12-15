"""Auditoría local sin imprimir etiquetas, valores ni predicciones."""
import json
import random
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from collections import Counter, defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banco import design, digest, REV


def calendario(tasks, blocks):
    assert len(tasks) == 104 and len(blocks) == 22
    seen = defaultdict(list)
    first = Counter()
    for b in blocks:
        if b['block'] == 0:
            continue
        assert len(set(b['clips'])) == len(b['clips'])
        for key in b['clips']:
            if not seen[key]:
                first[b['method']] += 1
            seen[key].append((b['session'], b['block'], b['method']))
    assert len(seen) == 100 and set(first.values()) == {50}
    assert sum(tasks[k]['t90'] is not None for k in seen) == 90
    assert sum(len(v) == 3 for v in seen.values()) == 20
    for rows in seen.values():
        assert {v[2] for v in rows} == {'mental', 'reloj'}
        assert rows[0][0] == 1 and rows[-1][0] == 2
        assert all((a[0]*10+a[1]) - (b[0]*10+b[1]) >= 2 for a, b in zip(rows[1:], rows))
    assert not set(seen).intersection(k for b in blocks if not b['block'] for k in b['clips'])


def verificar(item):
    k, checksum = item
    path = folder/'pack/clips'/(k+'.mp4')
    assert digest(path) == checksum
    meta = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                      '-of', 'json', path]))['streams']
    assert len(meta) == 1 and meta[0]['codec_type'] == 'video'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '1',
                    '-i', path, '-f', 'null', '-'], check=True)


if __name__ == '__main__':
    for seed in range(200):
        calendario(*design(random.Random(seed)))
    folder = Path(sys.argv[1])
    p = json.loads((folder/'pack/programa.json').read_text())
    source = json.loads((folder/'plan.json').read_text())
    assert p['plan'] == digest(folder/'plan.json') and p['commit'] == REV
    assert source['protocol'] == digest(Path(__file__).resolve().parents[1]/'Protocolo.md')
    assert source['binary'] == digest(folder.parent/'fijo/build/Pulp.app/Contents/MacOS/Pulp')
    assert p['answers'] == digest(folder/'respuestas.json') and p['blocks'] == source['blocks']
    calendario(source['tasks'], p['blocks'])
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(verificar, p['hashes'].items()))
    print('OK · 200 sorteos, calendario local, huellas, vídeo sin audio y decodificación íntegra')
