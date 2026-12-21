"""Qué exigencias limitan los rescates. No produce decisiones alternativas."""

from rutas228 import T, ROOT, read, write
from regla232 import guard, rescue, safe, policy
from senal231 import features
from datos186 import transform
from lector226 import emit
import torch
import numpy as np


def describe(k):
    m, _, r = policy()
    with np.load(T / f"previo{k}.npz") as f:
        keys = f["keys"].tolist()
        x = transform(f["atlas"])
        inp = {name: f[name] for name in f.files if name not in ("atlas", "keys")}
    manifest = [
        a for a in read(T / "banco" / k / "Lecturas.json") if a["idx"] is not None
    ]
    assert keys == [v["key"] for v in manifest]
    geom = np.array(
        [bool((v["diagnostic"]["anatomy"] or {}).get("accepted")) for v in manifest]
    )
    prev = emit(inp, x, geom, [a["onset"] for a in manifest])
    rows = [v for v in read(ROOT / f"N{k}.json") if "checks232" in v]
    assert keys == [v["key"] for v in rows]

    def col(name, arr=prev):
        return np.asarray([v[name] for v in arr])

    a = features(
        x,
        col("forecast", rows),
        col("forecast"),
        col("score214"),
        col("confidence"),
        col("proposal"),
        col("checks226"),
        col("dates"),
        m["w"],
    )
    u = col("checks232", rows)
    pos = np.array([v["T"] is not None for v in rows])
    avail = geom & np.array([not v["220"] for v in rows])
    assert np.array_equal(avail & rescue(a, u, r), col("route232", rows) == "rescate")
    stages = {
        "rechazados220": avail,
        "contraste": u[:, 0] > r["raw"],
        "respaldoAnterior": a["confidence"] > 2.5,
        "cruce": (u[:, 1] > 3) & (u[:, 3] > 2) & (u[:, 2] > r["quality"]),
        "consenso": guard(a, u),
        "seguridad": safe(a, u) > r["safety"],
        "dispersion": a["spread"] < r["spread"],
        "precision": (u[:, 6] >= r["hit"])
        & (u[:, 7] >= r["wide"])
        & (u[:, 8] < r["error"]),
    }
    count = lambda v: np.array([sum(v & pos), sum(v & ~pos)], dtype=int)
    error = np.array(
        [abs(v["proposal232"] - v["T"]) if v["T"] is not None else np.inf for v in rows]
    )
    acc = avail.copy()
    report = {}
    for key, v in stages.items():
        acc &= v
        report[key] = np.concatenate(
            [
                count(acc),
                count(avail & v),
                [sum(acc & (error < 0.5)), sum(acc & pos & (error >= 1))],
            ]
        ).tolist()
    assert np.array_equal(acc, avail & rescue(a, u, r))
    return report


if __name__ == "__main__":
    torch.set_num_threads(1)
    d = {k: describe(k) for k in ["173", "deriva", "estres"]}
    d["total"] = {
        key: np.sum([g[key] for g in d.values()], 0).tolist() for key in d["173"]
    }
    print(d["total"])
    write(ROOT / "Filtros.json", d)
