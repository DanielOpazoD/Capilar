"""Medición de pared en el Mac y en Linux. Sin credenciales ni llamadas a la red."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from importlib.metadata import version
import json
import os
import platform
from statistics import median
from time import perf_counter

import comparar as bench

# Cada grado de concurrencia ocupa cada posición una vez. Siempre se puntúan cinco pliegues.
ORDEN = ((1, 2, 5), (2, 5, 1), (5, 1, 2))


def entrada():
    manifest = bench.validate()
    ref = json.loads((bench.HERE / 'Mac.json').read_text())
    data = {k: v for k, v in manifest.items() if k != 'id'}
    fingerprint = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    if manifest['id'] != fingerprint or fingerprint != ref['id']:
        raise ValueError('No coincide el banco de referencia.')
    return manifest, ref


def medir():
    manifest, ref = entrada()
    machine = dict(os=platform.system(), arch=platform.machine(), cpus=os.cpu_count(),
                   python=platform.python_version(), numpy=version('numpy'))
    trials, first = [], None
    for turn in ORDEN:
        for workers in turn:
            start = perf_counter()
            with ThreadPoolExecutor(max_workers=workers) as pool:
                rows = list(pool.map(bench.run, range(5)))
            elapsed = perf_counter() - start
            current = bench.summarize(manifest, rows)
            bench.equivalent(ref, current)
            if first is None:
                first = current
            bench.equivalent(first, current)
            trials.append(dict(workers=workers, wall_s=elapsed,
                               task_s=[r['seconds'] for r in rows],
                               kernel_s=[r['kernel'] for r in rows]))
    medians = {str(i): median(row['wall_s'] for row in trials if row['workers'] == i)
               for i in ORDEN[0]}
    return dict(machine=machine, median_s=medians, trials=trials, result=first)


if __name__ == '__main__':
    print(json.dumps(medir(), allow_nan=False, separators=(',', ':')))
