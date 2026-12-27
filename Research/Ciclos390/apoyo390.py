"""Lectura auxiliar de la cola por CPU. Mismo lector y archivos finales atómicos."""

import argparse
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from contextlib import suppress

from banco390 import GROUPS, ROOT, extract
from cuadros390 import capture

AUX = ROOT / "apoyo"


def init():
    import serie342

    extract()
    serie342.B = AUX


def pressure():
    raw = subprocess.check_output(["vm_stat"], text=True)
    size = int(raw.split("page size of ")[1].split()[0])
    used = int(raw.split("Pages occupied by compressor:")[1].split(".")[0].strip())
    return size * used / 2**30


def work(job):
    done = ROOT / "base" / (job[0].stem + ".json")
    if done.exists():
        return
    capture(job)
    # Publicación exclusiva. Si se adelantó el lector central, preservar su archivo.
    local = AUX / "base" / done.name
    with suppress(FileExistsError):
        os.link(local, done)
    assert local.read_bytes() == done.read_bytes()


def main():
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=float, default=9)
    a = ap.parse_args()
    import serie342

    serie342.B = ROOT
    serie342.SETS = GROUPS
    (AUX / "base").mkdir(parents=True, exist_ok=True)
    jobs = [job for tag in GROUPS for job in serie342.jobs(tag)]
    with ProcessPoolExecutor(a.workers, initializer=init) as pool:
        queue = []
        for i, job in enumerate(reversed(jobs)):
            if (ROOT / "base" / (job[0].stem + ".json")).exists():
                continue
            if len(queue) >= a.workers * 2:
                queue.pop(0).result()
            if i % 4 == 0 and pressure() > a.limit:
                print("Pausa por carga de memoria", flush=True)
                break
            queue.append(pool.submit(work, job))
            if i % 20 == 0:
                print("Cola", i, flush=True)
        for f in queue:
            f.result()


if __name__ == "__main__":
    main()
