"""Misma medición del video en las 660 regresiones históricas."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor

from observabilidad360 import HERE, B, extract, init

if __name__ == "__main__":
    folder = B.parent / "ciclos342"
    keys = []
    for tag in ("Regresion", "Adicional"):
        with (HERE.parent / "Ciclos354" / (tag + "358R.csv")).open() as f:
            keys.extend((folder, r["key"]) for r in csv.DictReader(f))
    with ProcessPoolExecutor(3, initializer=init) as pool:
        x = dict(pool.map(extract, keys))
    assert len(x) == 660
    (B / "calidad_historica.json").write_text(json.dumps(x, allow_nan=False))
    print(len(x), sum(bool(v["x"]) for v in x.values()))
