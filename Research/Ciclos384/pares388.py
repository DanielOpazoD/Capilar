"""Diagnóstico posterior. Comparar la misma trayectoria bajo cuatro luces."""

import json
from collections import defaultdict
from hashlib import sha256

import numpy as np

from metricas388 import HERE, load

LIGHTS = ("estable", "inversa", "descenso", "rebote")
ARMS = ("prior", "central", "multi")


def slot(r):
    for pos in range(4):
        name = f"{r['seed']}.{pos}.{r['light']}.354"
        if sha256(name.encode()).hexdigest()[:24] == r["key"]:
            return pos
    raise ValueError("Identidad fuera del diseño factorial")


def stress(rows):
    pairs = defaultdict(dict)
    for r in rows:
        if r["tag"] == "estres":
            pairs[r["seed"]][r["case"]] = r
    assert len(pairs) == 100
    summary = {}
    pairs = [(g["llega"], g["detenida"]) for g in pairs.values()]
    for a, b in pairs:
        assert all(a[k] == b[k] for k in ("seed", "family", "crf", "motion", "light"))
    summary["identical"] = sum(a["sha"] == b["sha"] for a, b in pairs)
    for label, subset in (
        ("all", pairs),
        ("before8", [(a, b) for a, b in pairs if float(a["T"]) < 8]),
        ("late", [(a, b) for a, b in pairs if float(a["T"]) >= 8]),
    ):
        d = {}
        for k in ("previa", "normal", "doble", "pares", "ambos", "conjunto"):
            field = k + "_event"
            delta = np.asarray(
                [
                    float(a[field]) - float(b[field])
                    for a, b in subset
                    if int(a["valid"]) and int(b["valid"])
                ]
            )
            d[k if k != "previa" else "red382"] = {
                "n": len(delta),
                "higher": int(sum(delta > 0)),
                "tie": int(sum(delta == 0)),
                "gap": float(delta.mean()),
                "near": int(sum(abs(delta) < 0.05)),
            }
        for k in ("anterior", "previa", "final"):
            d[k] = {
                "both": sum(bool(a[k + "_side"] and b[k + "_side"]) for a, b in subset),
                "usefulOnly": sum(
                    bool(a["stats"][k].get("useful") and not b[k + "_side"])
                    for a, b in subset
                ),
            }
        summary[label] = d
    return summary


def main():
    rows = load("Evaluacion388.csv")
    curves = json.loads((HERE / "Curvas388.json").read_text())
    groups = defaultdict(dict)
    for r in rows:
        if r["tag"] != "estres":
            groups[r["seed"], slot(r)][r["light"]] = r
    assert len(groups) == 160
    paired = []
    changed = defaultdict(int)
    for g in groups.values():
        assert set(g) == set(LIGHTS)
        group = [g[k] for k in LIGHTS]
        c = [curves[r["key"]] for r in group]
        assert len({(r["T"], r["case"], r["start"]) for r in group}) == 1
        assert all(v["target"] == c[0]["target"] for v in c)
        if float(group[0]["T"] or 0) < 6:
            continue
        for reader in ("anterior", "previa", "final"):
            states = [r[reader + "_side"] for r in group]
            changed[reader + "_variable"] += int(len(set(states)) > 1)
            changed[reader + "_any"] += int(any(states))
            changed[reader + "_four"] += int(all(states))
        paired.append(group)
    comparable = [g for g in paired if all(int(r["valid"]) for r in g)]
    out = {"n": len(paired), "complete": len(comparable), "decisions": dict(changed)}
    # Comparar el déficit con el valor simulado al mismo instante físico.
    dist = {}
    for arm in ARMS:
        values = []
        for g in comparable:
            err = []
            for r in g:
                q = curves[r["key"]]
                grid = 0.5 + np.arange(38) * 0.25
                end = np.asarray(q[arm])
                # Evaluar a 9 s desde la retirada simulada, interpolando la red.
                aligned = grid + float(r["origin"]) - float(r["start"])
                if not aligned[0] <= 9 <= aligned[-1]:
                    break
                err.append(np.interp(9, aligned, end) - np.interp(9, grid, q["target"]))
            if len(err) == 4:
                values.append(err)
        v = 100 * np.asarray(values)
        dist[arm] = {
            "n": len(values),
            "maePP": float(np.mean(abs(v))),
            "meanRangePP": float(np.ptp(v, axis=1).mean()),
            "medianRangePP": float(np.median(np.ptp(v, axis=1))),
            "maeByLightPP": dict(
                zip(LIGHTS, np.mean(abs(v), axis=0).tolist(), strict=True)
            ),
        }
    out["at9s"] = dist
    out["stress"] = stress(rows)
    out["light"] = {}
    for k in LIGHTS:
        u = [r for g in paired for r in g if r["light"] == k]
        out["light"][k] = {
            reader: {
                m: sum(r["stats"][reader].get(m, 0) for r in u)
                for m in ("joint", "valid", "under", "long", "useful")
            }
            for reader in ("anterior", "previa", "final")
        }
    (HERE / "Pares388.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    print(main())
