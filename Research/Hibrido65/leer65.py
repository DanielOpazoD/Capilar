"""Aplicar sin reentrenar la cadena completa protegida de 63. Evaluar por mano pareada."""

import csv
import json
import sys

import numpy as np
import torch
from ajustar63 import STAGES
from bandas64 import save
from decision63 import apply63, evidence
from evaluar61 import score, stats
from geometria63 import geometry
from geometria63 import stats as spatial
from inferir63 import baseline, digest, legacy, old, paths, predict
from proteccion63 import check, protect

from datos65 import ROOT
from piel65 import ARMS


def quant(data):
    if not len(data):
        return None
    return dict(
        zip(
            ("p25", "median", "p75", "p90", "max"),
            np.percentile(data, [25, 50, 75, 90, 100]).tolist(),
        )
    )


def decode_bank(name):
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
    return rows, out, z, raw, prev, q


def evaluate(name):
    rows, out, z, raw, prev, q = decode_bank(name)
    index = z["index"]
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
                "crf",
                "release",
                "cap",
                "atlas",
                "slot",
                "maxMotion",
                "inverseError",
                "jac",
            )
        }
        res = score(r, e)
        row = dict(**keep, **res, proposed=float(q["estimate"][lookup[i]]) if i in lookup else None)
        row["inherited60"] = bool(r["base"])
        row["activation"] = e["at"] if e else None
        results.append(row)
        sets.setdefault((r["seed"], r["case"]), {})[r["arm"]] = i
    assert all(
        len(g) == len(ARMS) and len({rows[i]["curve"] for i in g.values()}) == 1
        for g in sets.values()
    )
    with (ROOT / (name + "-lecturas.csv")).open("w") as f:
        c = csv.DictWriter(f, list(results[0]))
        c.writeheader()
        c.writerows(results)
    groups = {k: [(r, r) for r in results if r["arm"] == k] for k in ARMS}
    summary = {}
    for k, grp in groups.items():
        ss = {"total": stats(grp), "readable": sum(r["reason"] == "ok" for r, _ in grp)}
        for val in ("rapido", "dobleTiempo", "lento", "detenido", "nulo", "usual", "giro"):
            ss[val] = stats([(r, r) for r, _ in grp if val in (r["case"], r["condition"])])
        for typ in (True, False):
            ss["glove" if typ else "bare"] = stats([(r, r) for r, _ in grp if r["glove"] == typ])
        hands = sorted(set(r["seed"] for r, _ in grp))
        by = {(r["seed"], r["case"]): r for r, _ in grp}
        matches = [(by[i, "rapido"], by[i, "dobleTiempo"]) for i in hands]
        changes = [
            abs(v["seconds"] - 2 * x["seconds"]) for x, v in matches if x["valid"] and v["valid"]
        ]
        ss["clock"] = dict(
            n=len(changes), difference=quant(changes), within=sum(x < 0.5 for x in changes)
        )
        summary[k] = ss
    paired = {k: [] for k in ARMS}
    for g in sets.values():
        if all(i in lookup for i in g.values()):
            for k, i in g.items():
                paired[k].append(lookup[i])
    for k, ids in paired.items():
        sub = {a: b[ids] for a, b in geo.items()}
        summary[k]["geometry"] = spatial(sub)
        summary[k]["matched"] = len(ids)
    comparison = {}
    for k in ARMS[1:]:
        pairs = [(results[g["base64"]], results[g[k]]) for g in sets.values()]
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
            / 3.0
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
    differences = []
    for g in sets.values():
        a, b = (results[g[k]] for k in ("piel", "movil"))
        if a["valid"] and b["valid"]:
            differences.append(abs(a["seconds"] - b["seconds"]))
    mobility = dict(
        n=len(differences),
        diff=quant(differences),
        over=sum(t >= 0.5 for t in differences),
        fpGained=sum(
            not results[g["piel"]]["fp"] and results[g["movil"]]["fp"] for g in sets.values()
        ),
        fpLost=sum(results[g["piel"]]["fp"] and not results[g["movil"]]["fp"] for g in sets.values()),
    )
    record = dict(
        mobility=mobility, summary=summary, paired=comparison, curves=len(sets), hands=len(sets) // 5
    )
    save(ROOT / f"{name}-motor.json", json.loads(json.dumps(record, default=lambda a: a.item())))
    print({k: s["total"] for k, s in summary.items()})
    print(comparison)


if __name__ == "__main__":
    evaluate(sys.argv[1])
