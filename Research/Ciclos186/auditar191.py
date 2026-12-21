"""Diagnóstico descriptivo de los cambios del lector. Nunca se usa para ajustar."""

import numpy as np
from comparar191 import read, ROOT, report, compare


def analyze(rows):
    summary = {}
    for r in rows:
        if r["T"] is None or not r["190"]:
            continue
        err = compare(r, "190")[0]
        if not np.isfinite(err):
            continue
        error = r["190"]["t90"] - r["T"]
        onset = r["190"]["onset"] - r["start"]
        outcome = (
            "adelanto" if error <= -0.5 else "retraso" if error >= 0.5 else "acierto"
        )
        summary.setdefault(outcome, []).append(
            dict(
                key=r["key"],
                bank=r["bank"],
                seed=r["seed"],
                route=r["route190"],
                reference=r["T"],
                error=error,
                onset=onset,
                end=onset + error,
            )
        )
    breakdown = {}
    for name, rr in summary.items():
        breakdown[name] = dict(
            n=len(rr),
            hands=len(set(r["seed"] for r in rr)),
            onsetMAE=float(np.mean([abs(r["onset"]) for r in rr])),
            endMAE=float(np.mean([abs(r["end"]) for r in rr])),
            lateStart=sum(abs(r["onset"]) >= 0.25 for r in rr),
            residualMiss=sum(abs(r["end"]) >= 0.5 for r in rr),
        )
    conditions = {}
    for k in [0, 1, 2, 3]:
        group = [r for r in rows if r["bank"] == "estres" and r["slot"] // 2 == k]
        conditions[k] = {name: report(group, name) for name in ("178", "182", "190")}
    return dict(
        breakdown=breakdown,
        conditions=conditions,
        misses=summary.get("adelanto", []) + summary.get("retraso", []),
    )


def contrasts(rows):
    # Diferencias de las puntuaciones sobre las mismas manos. No se multiplican
    # las cuatro perturbaciones de una mano como réplicas independientes.
    r = [e for e in rows if e["bank"] == "estres" and e.get("predictions")]
    keys = ["uniforme", "pareada", "pronostico", "doble", "angular"]
    probs = np.array([[e["predictions"][k] for k in keys] for e in r])
    times = np.array([e["T"] or np.inf for e in r])
    y = np.isfinite(times)
    grid = 0.5 + np.arange(38) * 0.25
    rps = ((np.cumsum(probs, 2)[:, :, :38] - (times[:, None, None] <= grid)) ** 2).mean(
        2
    )
    brier = ((1 - probs[:, :, -1]) - y[:, None]) ** 2
    rng = np.random.default_rng(191187)
    ids = np.array([e["seed"] for e in r])
    hands = np.unique(ids)
    w = rng.dirichlet(np.ones(len(hands)), 15000)

    def compare_pair(value, i, j):
        means = np.array(
            [np.mean(value[ids == k, i] - value[ids == k, j]) for k in hands]
        )
        d = w @ means
        return dict(
            mean=float(means.mean()),
            interval=np.quantile(d, [0.025, 0.975]).tolist(),
            lower=float((d < 0).mean()),
        )

    return {
        keys[i] + "-" + keys[j]: dict(
            brier=compare_pair(brier, i, j), rps=compare_pair(rps, i, j)
        )
        for i, j in [(1, 0), (2, 1), (3, 2), (4, 2)]
    }


if __name__ == "__main__":
    import json

    rows = read(ROOT / "Lecturas.json")
    results = analyze(rows)
    results["contrasts"] = contrasts(rows)
    p = ROOT / "Diagnostico.json"
    text = json.dumps(results, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    if p.exists():
        assert p.read_text() == text
    else:
        p.write_text(text)
    print(results["breakdown"])
