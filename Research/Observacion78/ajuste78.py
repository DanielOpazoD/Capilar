"""Post-plan secondary analysis. Fit solely on prior 77 films. No effect on primary results."""

import numpy as np
from scipy.optimize import least_squares
from inferir78 import HERE, HOME, sha
from referencia78 import CAL, EXAM, entrada, match, get
from rasgos77 import describe
from evaluar75 import interval
import json, sys


def features(e, q, prob):
    # Separate disagreement about timing from the evidence for admission.
    a = describe(prob.mean(0, keepdims=True))[0]
    t = e["t90"] + e["onset"] - q["start"]
    return np.clip(
        [
            1,
            (t - 4) / 3,
            a[1] - t,
            a[2] - t,
            a[3] - t,
            (a[0] - 0.75) * 3,
            (a[4] - 0.5) * 3,
            a[5] - 1,
        ],
        -1.5,
        1.5,
    )


def samples(g):
    with np.load(HOME / f"{g}-78.npz") as d:
        p = d["p"]
    rows = match(g, entrada(g))
    return [
        (r, features(r["prior"], r["q"], z))
        for r, z in zip(rows, p, strict=True)
        if r["prior"]
    ]


def fit():
    items = sum((samples(g) for g in CAL), [])
    valid = [
        (r, a) for r, a in items if r["T"] and r["prior"]["at"] >= r["start"] + r["T"]
    ]
    x = np.array([a for _, a in valid])
    y = np.array([r["T"] - r["prior"]["t90"] for r, a in valid])

    def err(b):
        res = x @ b - y
        # smooth L1 at 250 ms and L2 shrinkage
        return np.r_[
            res * np.sqrt(2 / (1 + np.sqrt(1 + (res / 0.25) ** 2))), np.sqrt(12) * b
        ]

    b = least_squares(err, np.zeros(x.shape[1])).x
    dest = HERE / "Ajuste.json"
    assert not dest.exists()
    dest.write_text(
        json.dumps(
            dict(n=len(y), beta=b.tolist(), source=sha(HERE / "ajuste78.py")), indent=1
        )
    )
    print(len(y), b)


def correction(e, q, p, config):
    if not e or p is None:
        return e
    bias = np.clip(features(e, q, p) @ np.array(config["beta"]), -0.35, 0.35)
    return dict(
        e,
        t90=float(np.clip(e["t90"] + bias, 0.5, 9.9)),
        reviewAt=max(e["at"], q["start"] + 9.9),
    )


def test():
    from evaluar61 import score, stats

    cfg = json.loads((HERE / "Ajuste.json").read_text())
    assert cfg["source"] == sha(HERE / "ajuste78.py")
    with np.load(HOME / f"{EXAM}-78.npz") as d:
        table = dict(zip(entrada(EXAM)["key"], d["p"], strict=True))
    rows = get(EXAM)
    for r in rows:
        r["74B"] = score(r, r["prior"])
        r["75"] = score(r, correction(r["prior"], r["q"], table.get(r["key"]), cfg))
        assert r["74B"]["fp"] == r["75"]["fp"]
    out = {
        label: stats([(r, r[k]) for r in rows])
        for label, k in [("77C", "74B"), ("78B", "75")]
    }
    out["ci"] = interval(rows)
    out["gain"] = sum(r["75"]["hit"] and not r["74B"]["hit"] for r in rows)
    out["lost"] = sum(r["74B"]["hit"] and not r["75"]["hit"] for r in rows)
    (HERE / "Secundario.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    fit() if sys.argv[1] == "fit" else test()
