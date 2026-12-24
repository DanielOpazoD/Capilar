"""Aprende el residuo tras decidir por separado si una cifra está justificada."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("Ajuste436R.json")


def features(m, b, g, s, h):
    base = b["before"]
    return [
        base,
        max(0, base - 5.5),
        max(0, base - 6.8),
        b["median"] - base,
        b["anchored"] - base,
        h["time"] - base,
        h["before"] - base,
        g["shortTime"] - base,
        g["time"] - base,
        h["late"],
        g["late"],
        b["p8"],
        b["gap8"],
        b["gapEnd"],
        b["slopeEnd"],
        b["spread"],
        m["clock"] - base,
        m["directa"] - base,
        m["forma"] - base,
        m["pareada"] - base,
        m["fisica"] - base,
        m["snr"],
        m["quality"],
        m["d6"],
        m["d8"],
        m["end"],
        m["slope"],
        m["central"],
        m["edge"],
        m["advance"],
        g["joint"],
        g["cross"],
        s["cross"],
        s["area"],
        s["peak"],
        s["lost"],
    ]


def design(x, model):
    z = np.clip((x - model["mean"]) / model["scale"], -3, 3)
    return np.column_stack([np.ones(len(x)), z])


def fit(x, t, ridge=100):
    model = {"mean": x.mean(0).tolist(), "scale": x.std(0).clip(1e-5).tolist()}
    z = design(x, model)
    target = np.clip(t - x[:, 0], -1.5, 1.5)
    coef = np.zeros(z.shape[1])
    for _ in range(12):
        weight = 1 / np.sqrt(1 + ((z @ coef - target) / 0.4) ** 2)
        weighted = z.T * weight
        coef = np.linalg.solve(
            weighted @ z + ridge * np.eye(len(coef)), weighted @ target
        )
    model["coef"] = coef.tolist()
    return model


def predict(x, model):
    return x[:, 0] + design(x, model) @ model["coef"]


@lru_cache
def load():
    return json.loads(FILE.read_text())["model"]


def candidate(m, b, g, s, h):
    return float(predict(np.array([features(m, b, g, s, h)]), load())[0])


def data():
    from datos432 import SELECT, Z6

    rows = []
    for i, lines in enumerate(
        zip(
            *(
                map(json.loads, (Z6 / (name + ".jsonl")).open())
                for name in ("dev", "gpu", "espacio433", "reloj435")
            ),
            strict=True,
        )
    ):
        r, raw, s, h = lines
        k = i // 960
        if k not in SELECT or not r[1]["valid"]:
            continue
        t, m, _, _, previous, *_ = r
        prev = (previous["final"] or {}).get("t") or 0
        rows.append([k, t or 0, prev, *features(m, r[-2], raw["conjunto"], s, h)])
    return np.asarray(rows)


if __name__ == "__main__":
    from datos432 import Z6

    a = data()
    np.save(Z6 / "ajuste.npy", a)
    bank, t, old = a[:, :3].T
    x = a[:, 3:]
    allowed = (t > 0) & (t < 8)
    result = fit(x[allowed], t[allowed])
    FILE.write_text(
        json.dumps({"n": int(allowed.sum()), "model": result}, indent=1) + "\n"
    )
