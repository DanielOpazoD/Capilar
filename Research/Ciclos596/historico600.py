"""Reconstrucción retrospectiva de la señal pasiva de los siete bancos 588."""

import csv
import json
import operator
from functools import lru_cache, reduce

import numpy as np
from banco576 import family
from decision593 import RULE, candidate, decisions
from inferir591 import predict
from nativo594 import read
from observacion576 import features
from optica590 import observe

from banco596 import HERE, WORK, spatial

ORIGIN = WORK.parent / "ciclos584"
CSV = HERE.parent / "Ciclos584/Comparacion588.csv"
BANKS = ("cuadros", "retoB", "solapeB", "nuevo", "adverso", "reto", "solape")


@lru_cache(2)
def gen(seed, hard):
    return {k: (z, q, p) for k, _, _, z, q, p in family(seed, shift=hard)}


def key(name, r):
    if name == "cuadros":
        return r["archivo"]
    # Según el generador de 588 los casos de luz activa reutilizan la señal pasiva.
    own = name in ("nuevo", "adverso") and r["caso"] in ("detenida", "pendiente")
    return r["grupo"], r["caso"] if own else "llega"


def build(name, hist):
    rows = json.loads((ORIGIN / f"{name}_y.json").read_text())
    with np.load(ORIGIN / f"{name}_x.npz") as f:
        z = f["largo"]
    cache = {}
    ids = []
    samples = []
    legacy = []
    for i, r in enumerate(rows):
        k = key(name, r)
        if k not in cache:
            if name == "cuadros":
                rgb, q, p, _ = read(
                    json.loads((ORIGIN / "camara588" / k).read_bytes()),
                    r.get("inicioUS") or 4000000,
                )
            else:
                rgb, q, p = gen(
                    k[0], name == "adverso" or r.get("variante") == "adversa"
                )[k[1]]
            valid = np.isfinite(rgb).all() and np.isfinite(q).all()
            check = features(rgb, q, p) if valid else np.full_like(z[i], np.nan)
            cache[k] = (len(samples), check)
            samples.append(spatial(rgb, q, p) if valid else np.zeros((101, 32), "f"))
            legacy.append(observe(rgb, q, p) if valid else np.zeros((101, 24), "f"))
        j, check = cache[k]
        if not np.array_equal(z[i], check, equal_nan=True):
            raise ValueError((name, i, k))
        ids.append(j)
    old = {r["id"]: r for r in hist if r["banco"] == name}
    times = {
        m: np.array([float(old[r["id"]][m] or "nan") for r in rows])
        for m in ("c582", "c588b")
    }
    index = []
    for r in rows:
        h = old[r["id"]]
        assert h["causa"] == r["caso"] and (
            float(h["t90_programado"] or 0) == (r["verdad"] or 0)
        )
        assert int(h["familia"]) == r["grupo"]
        index.append(
            {
                "id": name + "/" + str(r["id"]),
                "grupo": r["grupo"],
                "caso": r["caso"],
                "verdad": r["verdad"],
                "banco": name,
            }
        )
    with np.load(ORIGIN / f"{name}_base.npz") as f:
        base = f["c582"]
    np.testing.assert_allclose(times["c582"], base, equal_nan=True, atol=0.00001)
    print(name, "verificadas", len(rows), "fuentes", len(samples), flush=True)
    x = np.stack(legacy)
    pred = np.zeros((len(x), 4, 4, 13))
    for arm in range(3):
        pred[:, arm] = predict(x, arm)
    c = {k: v[ids] for k, v in candidate(x, pred).items()}
    times["c594"] = decisions(c, base, json.loads(RULE.read_text())["corte"])["union"]
    return {"x": np.stack(samples)[ids], **times}, index


def main():
    with CSV.open(encoding="utf-8-sig") as f:
        hist = list(csv.DictReader(f))
    data, index = zip(*(build(name, hist) for name in BANKS), strict=True)
    joined = {k: np.concatenate([part[k] for part in data]) for k in data[0]}
    labels = reduce(operator.iadd, index, [])
    assert len(labels) == len({r["id"] for r in labels}) == 15992
    assert joined["x"].shape == (15992, 101, 32) and np.isfinite(joined["x"]).all()
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = WORK / "historico.tmp.npz"
    np.savez(tmp, **joined)
    (WORK / "historico.json").write_text(json.dumps(labels, allow_nan=False))
    tmp.replace(WORK / "historico.npz")
    print("Verificadas", len(labels), "filas")


if __name__ == "__main__":
    main()
