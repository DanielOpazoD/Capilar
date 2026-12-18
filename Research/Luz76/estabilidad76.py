"""Aplicar las reglas congeladas a películas con igual T90 y distinto brillo del tejido."""

import numpy as np
import torch
from capas66 import save, sha
from evaluar61 import score

from bancos76 import HERE  # isort: skip
import inferir75
import perfiles75
from base74 import read
from contraluz75 import robust, trial
from pares75 import ROOT, VARIANTS, sample
from politica76 import decide, verify
from politica_b74 import FROZEN as PRIOR
from politica_b75 import decide as first
from vigilancia75 import analyze

import inferir76
import perfiles76
from selector76 import choose


def summary(rows, key, mode):
    def times(m):
        return {r["key"]: r[key] for r in rows if r["mode"] == m}

    a, b = times("original"), times(mode)
    assert set(a) == set(b) and len(a) == 128
    delta = [abs(v - b[k]) for k, v in a.items() if v is not None and b[k] is not None]
    return dict(
        pairs=len(a),
        both=len(delta),
        median=float(np.median(delta)) if delta else None,
        average=float(np.mean(delta)) if delta else None,
        over=sum(int(v >= 0.5) for v in delta),
        lost=sum(int(v is not None and b[k] is None) for k, v in a.items()),
        gained=sum(int(v is None and b[k] is not None) for k, v in a.items()),
    )


def main():
    verify()
    torch.set_num_threads(2)
    records = []
    for _, _, seed in sample():
        p = read(ROOT / f"{seed}.json")
        assert p["policy"] == sha(PRIOR)
        records.extend(p["rows"])
    assert len(records) == 384
    xs = np.stack(
        [
            np.load(ROOT / (r["mode"] + "-" + r["key"] + ".npy"), allow_pickle=False)
            for r in records
            if r["x"]
        ]
    )
    prev = inferir75.load()
    prior = perfiles75.signatures(prev, xs)
    current = perfiles76.signatures(inferir76.load(), xs)
    aux = analyze(xs)
    j = 0
    fp = []
    for r in records:
        q, x = r["q"], r["x"]
        d = z = u = route = None
        if x:
            d, z, u = prior[j], current[j], aux[j]
            route = choose(x, d, z)
        old, why = first(r["event"], q, x, d, u)
        if (
            old
            and why == "juez de color"
            and not robust(d, trial(prev, xs[j : j + 1])[0])
        ):
            old = None
        e, _ = decide(old, q, x, d, u, z, route)
        if score(r, e)["fp"] and not score(r, old)["fp"]:
            fp.append((r["key"], r["mode"]))
        r["75C"] = old["t90"] if old else None
        r["76"] = e["t90"] if e else None
        for k, t in [("previous", d and d["t"]), ("selector", route and route["t"])]:
            r[k] = float(t + q["start"] - r["start"]) if t is not None else None
        if x:
            j += 1
    assert j == len(xs)
    stats = {
        m: {k: summary(records, k, m) for k in ("75C", "76", "previous", "selector")}
        for m in VARIANTS[1:]
    }
    print(stats, fp)
    save(HERE / "Estabilidad.json", dict(summary=stats, extraFP=fp))


if __name__ == "__main__":
    main()
