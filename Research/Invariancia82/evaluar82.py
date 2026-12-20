"""Evaluación con la decisión congelada. Las referencias entran solo para puntuar."""

import csv
import json
from collections import Counter

import numpy as np
import torch
from auditoria.pares import score, audit
from banco82 import HERE
from datos82 import get, TEST
from inferir82 import load, predict
from politica82 import policy, decide, scores
from selector82 import votes, weights, GRID, sigmoid
from sellar82 import verify


def save(name, obj):
    (HERE / name).write_text(
        json.dumps(obj, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
    )


def reader_batch(rr, x, z, old, phys, nets):
    net = predict(nets, x)
    v = votes(z, old, phys, net, weights())
    sc = scores(v)[:, policy()["route"]]
    for r in rr:
        i = r["idx"]
        a = None if i is None else v[i]
        event, reason = decide(r["base"], r["onset"], a, policy())
        r.update(
            event=event, reason=reason, confidence=None if i is None else float(sc[i])
        )
    return net


def clocks(rows, x, nets, net):
    """Prueba diagnóstica en perfiles con fecha de referencia visible, sin cambiar admisión."""
    ok = [r for r in rows if r["idx"] is not None]
    assert [r["idx"] for r in ok] == list(range(len(net)))
    y = np.array([r["T"] or 0 for r in ok])
    t = np.array([r["T"] + r["start"] - r["onset"] if r["T"] else 0 for r in ok])
    idx = np.flatnonzero(y > 0)
    cutoff = np.clip(t[idx] + 0.5, 0.5, 9.75)
    short = predict(nets, x[idx], cutoff)
    pairs = {(r["seed"], r["slot"]): r["idx"] for r in ok}
    out = {}
    for k, label in enumerate(("general", "general_pares", "experto", "experto_pares")):
        group = net[:, k * 3 : k * 3 + 3]
        dates = group[:, :, :38].mean(1) @ GRID
        prob = sigmoid(group[:, :, 38]).mean(1)
        date_short = short[:, k * 3 : k * 3 + 3, :38].mean(1) @ GRID
        out[label] = {}
        for name, mask in [
            ("all", y > 0),
            ("fast", (y > 0) & (y < 4)),
            ("long", y >= 4),
            ("slow", y >= 6),
        ]:
            a = mask[idx]
            err = np.abs(dates[mask] - t[mask])
            shift = [
                abs(dates[i] - dates[pairs[s, j]])
                for (s, slot), i in pairs.items()
                for orig, j in [(0, 6), (2, 7)]
                if slot == orig and mask[i] and (s, j) in pairs
            ]
            out[label][name] = dict(
                profiles=len(err),
                mae=float(err.mean()),
                hits=int((err < 0.5).sum()),
                pairs=len(shift),
                meanShift=float(np.mean(shift)),
                truncatedMae=float(np.abs(date_short[a] - t[idx][a]).mean()),
                truncatedShift=float(np.abs(date_short[a] - dates[idx][a]).mean()),
                clipped=int((t[idx][a] + 0.5 > 9.75).sum()),
            )
        out[label]["brier"] = float(np.mean((prob - (y > 0)) ** 2))
    return out


def table(rr, name):
    with (HERE / name).open("w") as f:
        for j, r in enumerate(rr):
            line = {
                k: r[k]
                for k in (
                    "key",
                    "arm",
                    "seed",
                    "slot",
                    "camera",
                    "glove",
                    "mode",
                    "start",
                    "T",
                    "onset",
                    "reason",
                    "confidence",
                )
            }
            for label, key in [("81", "base"), ("82", "event")]:
                e = r[key]
                fields = score(r, e)
                for k in ("t90", "at", "onset"):
                    line[label + "_" + k] = e and e[k]
                for k in ("valid", "hit", "fp", "early", "error"):
                    line[label + "_" + k] = fields[k]
            if j == 0:
                w = csv.DictWriter(f, fieldnames=list(line), lineterminator="\n")
                w.writeheader()
            w.writerow(line)


def advance(report):
    def better(d):
        a, b = d["81"], d["82"]
        return bool(
            a["valid"]
            and b["valid"] > a["valid"]
            and b["hit"] > a["hit"]
            and b["precision"] >= a["precision"]
            and b["mae"] <= a["mae"]
        )

    g = report["global"]
    p = g["paired"]
    return dict(
        globalImproved=better(g["all"]),
        slowImproved=better(g["slow"]),
        slowPaired=p["slow"]["82"]["bothHit"] > p["slow"]["81"]["bothHit"],
        globalPaired=p["total"]["82"]["bothHit"] >= p["total"]["81"]["bothHit"],
        noNewFalse=not report["newFPs"],
    )


def main():
    verify()
    torch.set_num_threads(3)
    rr, x, z, old, phys = get("test82")
    assert len(rr) == 1200
    for g, group in TEST.items():
        assert {r["seed"] for r in rr if r["arm"] == g} == set(group)
    nets = load()
    net = reader_batch(rr, x, z, old, phys, nets)
    save("Lecturas.json", rr)
    table(rr, "Comparacion.csv")
    report = audit(rr)
    assert report["global"]["slow"]["81"]["crossings"] == report["global"]["slow"]["82"]["crossings"] == 160
    save("auditoria/Pares.json", report)
    result = dict(
        decision=advance(report),
        internal=clocks(rr, x, nets, net),
        reasons=Counter(r["reason"] for r in rr if r["T"] and not r["event"]),
        reasonsSlow=Counter(
            r["reason"] for r in rr if (r["T"] or 0) >= 6 and not r["event"]
        ),
    )
    save("Resultados.json", result)
    print(result["decision"], flush=True)


if __name__ == "__main__":
    main()
