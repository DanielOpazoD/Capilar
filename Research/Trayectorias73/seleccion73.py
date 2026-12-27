"""Solo desarrollo y controles nuevos de calibración. Cada mano permanece en una única fuente."""

import json
import math
from collections import Counter

import numpy as np
from capas66 import save, sha

from banco73 import HERE
from evidencia73 import describe
from inferir73 import path
from politica73 import POLICY, decide, reason, sources, strength
from preparar73 import BANKS, meta


def read(p):
    return json.loads(p.read_text())


def records(group, name):
    cards = read(HERE / "Entrenamiento.json")
    families = [c["family"] for c in cards]
    info = read(meta(group, name))
    with np.load(path(group, name), allow_pickle=False) as f:
        assert (
            f["model"].item() == sha(HERE / "Entrenamiento.json")
            and info["source"] == f["source"].item()
        )
        values = dict(zip(f["keys"], f["values"], strict=True))
    for r in info["rows"]:
        y = values.pop(r["key"], None)
        a = r.pop("features")
        assert (a is None) == (y is None)
        yield dict(r, group=group, name=name, x=describe(a, y, families) if a else None)
    assert not values


def development():
    rows = []
    by = {}
    for group in ("desarrollo", "control"):
        for name in BANKS[group][1]:
            for r in records(group, name):
                seed = r["seed"]
                if name in ("estres", "reto"):
                    assert seed in by and not r["T"]
                else:
                    assert by.setdefault(seed, name) == name
                r["fold"] = by[seed]
                rows.append(r)
    return rows


def calibrate(rows):
    eligible = [
        r for r in rows if not r["old"] and r["T"] is None and not reason(r["x"])
    ]
    peak = max([1.70] + [strength(r["x"]) for r in eligible])
    return dict(
        enabled=True,
        threshold=math.ceil((peak + 0.20) * 100) / 100,
        floor=1.65,
        controls=len(eligible),
        peak=peak,
    )


def summarize(rows, cfg):
    misses = Counter()
    errors = []
    fp = 0
    for r in rows:
        if r["old"]:
            continue
        p, why = decide(r["x"], r["startFound"], cfg)
        misses[why] += 1
        if not p:
            continue
        if r["T"] is None or p["at"] < r["T"] + r["start"]:
            fp += 1
        else:
            errors.append(abs(p["t90"] - r["T"]))
    return dict(
        hands=len({r["seed"] for r in rows}),
        total=len(rows),
        fp=fp,
        valid=len(errors),
        hit=sum(v < 0.50 for v in errors),
        mae=sum(errors) / len(errors) if errors else None,
        reasons=misses,
    )


if __name__ == "__main__":
    import sys

    rows = development()
    cfg = calibrate(rows)
    full = summarize(rows, cfg)
    folds = {}
    for k in sorted({r["fold"] for r in rows}):
        c = calibrate([r for r in rows if r["fold"] != k])
        folds[k] = dict(
            threshold=c["threshold"],
            **summarize([r for r in rows if r["fold"] == k], c),
        )
    print(cfg, full, [(k, d["fp"], d["valid"], d["hit"]) for k, d in folds.items()])
    if "--cerrar" in sys.argv:
        assert not POLICY.exists() and full["fp"] == 0
        save(POLICY, dict(**cfg, development=full, folds=folds, sources=sources()))
