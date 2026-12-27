"""Auditoría posterior de pérdidas del 202 y cambios por mano, sin ajustar el lector."""

import json
from collections import Counter
import numpy as np
from comparar209 import read, ROOT, compare


def reasons(rows, rule):
    causes = Counter()
    for r in rows:
        if not r["202"] or r["208"] or r["T"] is None:
            continue
        q = np.array(r["forecast"]).mean(0)
        score = r["score208"]
        linked = [
            name
            for name, test in [
                ("cruce", score[0] <= rule["cross"]),
                ("detencion", q[41] >= rule["near"]),
                ("ausencia", q[38] >= rule["guard"]),
                ("segundo", score[2] <= rule["veto"]),
            ]
            if test
        ]
        assert linked
        causes["+".join(linked)] += 1
        for k in linked:
            causes["incluye_" + k] += 1
        causes["total"] += 1
        causes["aciertos"] += int(compare(r, "202")[0] < 0.5)
    return dict(causes)


def paired(rows):
    groups = {}
    for r in rows:
        if r["T"] is None:
            continue
        a = groups.setdefault(r["seed"], np.zeros((2, 4)))
        for j, k in enumerate(("202", "208")):
            e = compare(r, k)[0]
            a[j] += [1, np.isfinite(e), e < 0.5, e if np.isfinite(e) else 0]
    obs = np.stack(list(groups.values()))
    rng = np.random.default_rng(209)
    weights = rng.dirichlet(np.ones(len(obs)), 30000)
    n, v, h, error = np.moveaxis(
        (weights @ obs.reshape(len(obs), -1)).reshape(-1, 2, 4), 2, 0
    )
    result = dict(hands=len(obs))
    for key, m in dict(
        coverage=v / n, hit=h / n, precision=h / v, mae=error / v
    ).items():
        diff = m[:, 1] - m[:, 0]
        result[key] = np.quantile(diff, [0.025, 0.5, 0.975]).tolist()
    return result


if __name__ == "__main__":
    rows = read(ROOT / "Lecturas.json")
    rule = read(ROOT / "Politica.json")["rule"]
    slow = [r for r in rows if r["bank"] == "estres"]
    short = [r for r in rows if r["T"] and r["T"] < 3]
    result = dict(
        all=reasons(rows, rule),
        fast=reasons(short, rule),
        slow=reasons(slow, rule),
        slowDelta=paired(slow),
        fastDelta=paired(short),
    )
    path = ROOT / "Motivos.json"
    if path.exists():
        assert read(path) == result
    else:
        path.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    print(result)
