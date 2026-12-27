"""Aplicar sin reentrenar la cadena completa protegida de 63. Evaluar por mano pareada."""

import csv
import json
import sys

import numpy as np
import torch
from ajustar63 import STAGES
from decision63 import apply63, evidence
from evaluar61 import score, stats
from geometria63 import geometry
from geometria63 import stats as spatial
from inferir63 import baseline, digest, legacy, old, paths, predict
from proteccion63 import check, protect

from bandas64 import ROOT, save
from pliegues64 import arms


def quant(data):
    if not len(data):
        return None
    return dict(
        zip(
            ("p25", "median", "p75", "p90", "max"),
            np.percentile(data, [25, 50, 75, 90, 100]).tolist(),
        )
    )


def evaluate(name):
    p = check()
    torch.set_num_threads(2)
    rows = json.loads((ROOT / (name + ".json")).read_text())
    assert all(digest(ROOT / name / "clips" / (r["key"] + ".mp4")) == r["sha"] for r in rows)
    with np.load(ROOT / f"{name}-vid.npz", allow_pickle=False) as f:
        z = dict(f)
    index = z["index"]
    assert np.array_equal(index, [i for i, r in enumerate(rows) if r["reason"] == "ok"])
    obs = {k: z[k] for k in ("x", "q", "support", "rest", "z", "zr", "qr", "index")}
    # El motor anterior necesita los motivos de abstención y el instante de retirada.
    blind = [{k: r.get(k) for k in ("base", "onset", "at", "why", "reason")} for r in rows]
    prev = legacy(obs, old.DEVICE)
    base, a, b = baseline(blind, obs, prev)
    raw = [predict(obs["z"], paths(k), old.DEVICE) for k in STAGES]
    q = evidence(obs, a, b, raw)
    out = protect(obs, raw[1], q, base, apply63(blind, obs, base, q, p))
    # Solo tras emitir o abstenerse se abren etiquetas y correspondencias.
    geo = geometry(z, raw[1], prev)
    results = []
    sets = {}
    lookup = {i: j for j, i in enumerate(index)}
    for i, (r, e) in enumerate(zip(rows, out)):
        keep = {
            k: r[k]
            for k in (
                "seed",
                "arm",
                "condition",
                "case",
                "kind",
                "glove",
                "fps",
                "width",
                "start",
                "T",
                "reason",
                "why",
                "key",
                "sha",
                "curve",
            )
        }
        res = score(r, e)
        row = dict(**keep, **res, proposed=float(q["estimate"][lookup[i]]) if i in lookup else None)
        results.append(row)
        sets.setdefault((r["seed"], r["case"]), {})[r["arm"]] = i
    assert all(
        len(g) == 3 and len({rows[i]["curve"] for i in g.values()}) == 1 for g in sets.values()
    )
    with (ROOT / (name + "-lecturas.csv")).open("w") as f:
        c = csv.DictWriter(f, list(results[0]))
        c.writeheader()
        c.writerows(results)
    groups = {k: [(r, r) for r in results if r["arm"] == k] for k in arms(name)}
    summary = {}
    for k, grp in groups.items():
        ss = {"total": stats(grp), "readable": sum(r["reason"] == "ok" for r, _ in grp)}
        for val in ("rapido", "lento", "detenido", "nulo", "usual", "giro"):
            ss[val] = stats([(r, r) for r, _ in grp if val in (r["case"], r["condition"])])
        summary[k] = ss
    paired = {k: [] for k in arms(name)}
    for g in sets.values():
        if all(i in lookup for i in g.values()):
            for k, i in g.items():
                paired[k].append(lookup[i])
    for k, ids in paired.items():
        sub = {a: b[ids] for a, b in geo.items()}
        summary[k]["geometry"] = spatial(sub)
        summary[k]["matched"] = len(ids)
    comparison = {}
    for k in arms(name)[1:]:
        pairs = [(results[g["original"]], results[g[k]]) for g in sets.values()]
        a, b = zip(*pairs)
        diff = [abs(y["seconds"] - x["seconds"]) for x, y in pairs if y["valid"] and x["valid"]]
        prop = [
            abs(y["proposed"] - x["proposed"])
            for x, y in pairs
            if y["T"] and x["proposed"] is not None and y["proposed"] is not None
        ]
        delta = {}
        for x, y in pairs:
            seed = x["seed"]
            delta[seed] = delta.get(seed, 0) + int(y["hit"]) - int(x["hit"])
        bs = (
            np.random.default_rng(6492).choice(list(delta.values()), (10000, len(delta))).mean(1)
            * 0.5
        )
        comparison[k] = dict(
            validBoth=len(diff),
            timeChange=quant(diff),
            internalChange=quant(prop),
            gained=sum(not x["valid"] and y["valid"] for x, y in pairs),
            lost=sum(x["valid"] and not y["valid"] for x, y in pairs),
            gainsHit=sum(not x["hit"] and y["hit"] for x, y in pairs),
            lossesHit=sum(x["hit"] and not y["hit"] for x, y in pairs),
            yieldDiff95=np.quantile(bs, [0.025, 0.975]).tolist(),
        )
    record = dict(summary=summary, paired=comparison, curves=len(sets), hands=len(sets) // 4)
    save(ROOT / f"{name}-motor.json", json.loads(json.dumps(record, default=lambda a: a.item())))
    print({k: s["total"] for k, s in summary.items()})
    print(comparison)


if __name__ == "__main__":
    evaluate(sys.argv[1])
