"""Exportar la referencia geométrica y los centros medidos de cuatro casos de estudio."""

import csv
import json
from pathlib import Path

import numpy as np
from trayectoria306 import sample

from diagnostico317 import BASE, physical
from extraer314 import init, run
from registro313 import windows
from sello316 import verify

ROOT = Path(__file__).resolve().parent


def points():
    for campaign, group, seed, item in [
        (306, "frontera", 26306031, 5),
        (312, "examen", 26400073, 4),
        (312, "frontera", 26606060, 5),
        (312, "frontera", 26606077, 4),
    ]:
        folder = BASE / f"ciclos{campaign}" / group / "reto"
        r = json.loads((folder / f"{seed}.json").read_text())[item]
        path = folder / "clips" / (r["key"] + ".mp4")
        frames, _, onset = windows(path)
        xy, _ = physical(path, r, frames, onset)
        old = sample(path)
        assert abs(float(old["start"]) - onset) < 1e-6
        with np.load(run(path)) as f:
            new = f["xy"]
        for j in range(39):
            z = {
                "seed": seed,
                "key": r["key"],
                "index": j,
                "time": "" if not j else 0.25 * (j + 1),
                "T": r["T"],
            }
            for name, arr in [
                ("known", xy),
                ("previous", old["zones"]),
                ("current", new),
            ]:
                z[name + "X"], z[name + "Y"] = map(float, arr[j, 0, :2])
            yield z


if __name__ == "__main__":
    verify()
    init()
    rows = list(points())
    assert len(rows) == 156
    with (ROOT / "Trayecto317.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    verify()
