"""Intervalos para diferencias de error interno. No son intervalos de una medición."""

import csv, json
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(file):
    with (ROOT / file).open() as f:
        return list(csv.DictReader(f))


def compare(rows):
    slow = [r for r in rows if float(r["T"] or 0) >= 6 and r["signal"] == "True"]
    assert len(slow) == len({r["seed"] for r in slow})
    err = {
        k: abs(np.array([float(r[k + "_med"]) - float(r["T"]) for r in slow]))
        for k in ("ref78", "reloj", "zonas", "camara", "mezcla")
    }
    rng = np.random.default_rng(792421)
    draws = rng.integers(len(slow), size=(10000, len(slow)))

    def confidence(z):
        return dict(
            delta=float(z.mean()),
            interval=np.quantile(z[draws].mean(1), [0.025, 0.975]).tolist(),
        )

    def compare(a, b):
        x, y = err[a], err[b]
        return dict(
            mae=confidence(y - x),
            hit=confidence((y < 0.5) * 1.0 - (x < 0.5) * 1.0),
            gain=int(((y < 0.5) & (x >= 0.5)).sum()),
            loss=int(((y >= 0.5) & (x < 0.5)).sum()),
        )

    return dict(
        n=len(slow),
        general=compare("ref78", "mezcla"),
        zonas=compare("reloj", "zonas"),
        camara=compare("zonas", "camara"),
    )


if __name__ == "__main__":
    a = read("Comparacion.csv")
    b = read("Replica.csv")
    (ROOT / "Pareado.json").write_text(
        json.dumps(
            dict(principal=compare(a), replica=compare(b), conjunto=compare(a + b)),
            indent=1,
        )
    )
