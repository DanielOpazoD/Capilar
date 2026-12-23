"""Diagnóstico interno de la señal. No cambia ni reabre las decisiones."""

import json
from collections import Counter, defaultdict

import numpy as np

from metricas412 import HERE, read


def paired(rows):
    groups = defaultdict(dict)
    for r in rows:
        if r["case"] not in ("detenida", "llega"):
            continue
        group = groups[
            tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))
        ]
        assert r["case"] not in group
        group[r["case"]] = r
    assert len(groups) == 384
    pairs = [(g["llega"], g["detenida"]) for g in groups.values()]
    assert sum(a["sha"] == b["sha"] for a, b in pairs) == 1
    out = {}
    for name, rr in [
        ("todas", pairs),
        ("7a8", [(a, b) for a, b in pairs if 7 <= float(a["T"]) < 8]),
        ("8a8.5", [(a, b) for a, b in pairs if float(a["T"]) >= 8]),
        ("18", [(a, b) for a, b in pairs if a["crf"] == "18"]),
        ("28", [(a, b) for a, b in pairs if a["crf"] == "28"]),
    ]:
        z = {}
        valid = [(a, b) for a, b in rr if int(a["valid"]) and int(b["valid"])]
        for k in [
            "rival",
            "conjunto_event",
            "independiente_event",
            "orden_event",
            "distancia_event",
            "ambos_event",
        ]:
            dif = np.asarray([float(a[k]) - float(b[k]) for a, b in valid])
            tied = abs(dif) < 1e-5
            z[k] = {
                "n": len(valid),
                "ties": int(tied.sum()),
                "ordered": float(((dif >= 1e-5).sum() + 0.5 * tied.sum()) / len(valid))
                if valid
                else None,
                "brier": float(
                    np.mean(
                        [
                            ((1 - float(a[k])) ** 2 + float(b[k]) ** 2) / 2
                            for a, b in valid
                        ]
                    )
                )
                if valid
                else None,
            }
        out[name] = z
    return out


def rejected(rows):
    data = {}
    for k in range(4):
        block = [r for r in rows if int(r["band"]) == k and r["case"] == "llega"]
        assert len(block) == 96
        missed = [r for r in block if not r["stats"]["final"]]
        signals = {}
        for field in (
            "priorMedian",
            "conjunto_median",
            "orden_median",
            "distancia_median",
            "ambos_median",
            "independiente_median",
        ):
            err = np.asarray(
                [float(r[field]) - float(r["T"]) for r in block if int(r["valid"])]
            )
            signals[field] = {
                "n": len(err),
                "mae": float(abs(err).mean()),
                "bias": float(err.mean()),
            }
        data[k] = {
            "abstentions": len(missed),
            "why": dict(Counter(r["decision"] for r in missed)),
            "latent": signals,
        }
    return data


def intervals(tests):
    # Pares de diferencias sobre las mismas 12 manos. La escena no es la unidad independiente.
    ids = np.random.default_rng(408).integers(12, size=(10000, 12))

    def stats(k):
        x = np.asarray(tests[k]["predictions"]).reshape(12, 8, 3)
        return np.stack(
            [
                abs(x[:, :, 2] - x[:, :, 0] - 2).mean(1),
                (np.diff(x, axis=2) > 0).all(2).mean(1),
                abs(x - [6.5, 7.5, 8.5]).mean((1, 2)),
            ],
            axis=1,
        )

    out = {}
    for ref in ["406", "independiente"]:
        d = stats("conjunto") - stats(ref)
        out[ref] = {}
        for j, key in enumerate(["maeDelta", "ordered", "mae"]):
            out[ref][key] = [
                float(d[:, j].mean()),
                *np.percentile(d[ids, j].mean(1), [2.5, 97.5]).tolist(),
            ]
    return out


if __name__ == "__main__":
    rr = read()
    tests = json.loads((HERE / "Velocidad412.json").read_text())
    result = {
        "pairs": paired(rr),
        "bands": rejected(rr),
        "differences": intervals(tests),
    }
    (HERE / "Auditoria412.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
