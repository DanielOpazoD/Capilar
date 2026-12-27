"""Examen descriptivo de las cinco hipótesis. Nunca se usa en el lector."""

import json

import numpy as np

from metricas436 import HERE, compare, read, tally


def calibration(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    assert len(y) and y.shape == p.shape and np.all((0 <= p) & (p <= 1))
    bins = []
    for lo in range(5):
        ids = np.minimum((5 * p).astype(int), 4) == lo
        bins.append(
            {
                "lower": lo / 5,
                "n": int(ids.sum()),
                "forecast": float(p[ids].mean()) if ids.any() else None,
                "observed": float(y[ids].mean()) if ids.any() else None,
            }
        )
    return {
        "n": len(y),
        "observed": float(y.mean()),
        "forecast": float(p.mean()),
        "brier": float(np.mean((p - y) ** 2)),
        "constant": float(y.var()),
        "bins": bins,
    }


def compare_pairs(a, b):
    d = np.asarray(a) - np.asarray(b)
    return {
        "n": len(d),
        "wins": int((d > 1e-6).sum()),
        "ties": int((abs(d) <= 1e-6).sum()),
        "losses": int((d < -1e-6).sum()),
    }


def main():
    rows = read()
    valid = [r for r in rows if int(r["valid"])]

    def field(k):
        return np.array([float(r[k]) for r in valid])

    t = np.array([float(r["T"] or 0) for r in valid])
    m = field("median430")
    truth = (t > 0) & (t < 8) & (m > 0) & (m < 8) & (abs(m - t) < 0.5)
    accuracy = {
        k: calibration(truth, field(k))
        for k in (
            "joint432",
            "event430",
            "cross432",
            "tabular_joint432",
            "temporal_joint432",
            "regional_joint432",
            "pareado_joint432",
        )
    }
    crossing = {
        k: calibration(t > 0, field(k)) for k in ("cross432", "event430", "cross433")
    }
    lut = {r["key"]: r for r in valid}
    pairs = [
        p
        for p in json.loads((HERE / "Pixeles436b.json").read_text())["pairs"]
        if p["key"] in lut and p["control"] in lut
    ]
    optics = {}
    for group in (0, 18, 28):
        sub = [p for p in pairs if not group or p["crf"] == group]

        def values(k, which, sub=sub):
            return [float(lut[p[which]][k]) for p in sub]

        optics[group] = {
            "order": {
                k: compare_pairs(values(k, "key"), values(k, "control"))
                for k in (
                    "cross432",
                    "event430",
                    "cross433",
                    "peak433",
                    "area433",
                    "joint432",
                )
            },
            "loss": calibration(
                [p["afterT90"]["frames"] == 0 for p in sub] * 2,
                values("lost434", "key") + values("lost434", "control"),
            ),
            "identical": sum(p["sameMovie"] for p in sub),
        }
    late = {
        k: calibration(t[t > 0] >= 8, field(k)[t > 0]) for k in ("late435", "late432")
    }
    clocks = {}
    for label, lo, hi in [
        ("six", 6, 7),
        ("seven", 7, 8),
        ("edge", 7.8, 8.200001),
        ("late", 8, 8.500001),
    ]:
        selected = (t >= lo) & (t < hi)
        clocks[label] = {}
        for k in ("time435", "before435", "median430", "time432", "shortTime432"):
            d = field(k)[selected] - t[selected]
            clocks[label][k] = {
                "n": len(d),
                "mae": float(abs(d).mean()),
                "bias": float(d.mean()),
                "within": int((abs(d) < 0.5).sum()),
            }
    edge = [r for r in rows if 7.8 <= float(r["T"] or 0) <= 8.2]
    risks = {k: tally(edge, k) for k in ("anterior", "prev430", "final")}
    gains = {k: compare(rows, "final", k) for k in ("prev430", "sinReloj", "sinArea")}
    report = {
        "accuracy": accuracy,
        "crossing": crossing,
        "optics": optics,
        "late": late,
        "clocks": clocks,
        "edge": risks,
        "gains": gains,
    }
    (HERE / "Auditoria436.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
