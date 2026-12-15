"""Reevaluar todas las cifras con la protección posterior a la decisión de medir.

Las dos primeras series ya se procesaron completas con 2.1.12 y la compilación 32.
La 33 solo cambia una prueba dentro de RefreshReview. Se reejecutan todos los
archivos que pueden entrar en ella. El cierre se ejecuta completo con ambos motores.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import load, require
from Research.Sesgo13.evaluar import VARIANTS, verify


def batch(job):
    binary, paths = job
    env = dict(os.environ, CAPILAR_AUDIT='1')
    for k in ('CAPILAR_REFERENCE_215', 'PULP_DIAG', 'EXPORT', 'SUBSET'):
        env.pop(k, None)
    rows = subprocess.check_output([binary, *paths], text=True, env=env)
    data = list(map(json.loads, rows.splitlines()))
    require([v['id'] for v in data] == [p.stem for p in paths], 'Cambió el orden')
    return data


def check(root, exe):
    dest = root/'protegido'
    dest.mkdir(exist_ok=True)
    for name in VARIANTS:
        base = load(root/'ref'/(name+'.jsonl'))
        first = load(root/'candidato'/(name+'.jsonl'))
        require(len(base) == 640 and base.keys() == first.keys(), 'Lote incompleto')
        targets = []
        for k, v in base.items():
            verify(v, first[k])
            if v.get('point'):
                targets.append(root/'build'/name/(k+'.mp4'))
        jobs = [(exe, targets[i:i+6]) for i in range(0, len(targets), 6)]
        with ThreadPoolExecutor(int(os.getenv('THREADS', 4))) as pool:
            results = [row for data in pool.map(batch, jobs) for row in data]
        for row in results:
            verify(base[row['id']], row)
        # El archivo conserva únicamente las cifras realmente reanalizadas.
        with (dest/(name+'.jsonl')).open('w') as stream:
            for row in results:
                print(json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False), file=stream)
        print(name, len(results), 'cifras reprocesadas', flush=True)


if __name__ == '__main__':
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
