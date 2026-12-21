"""Auditoría reproducible del registro espacial sin videos fuente ni inferencia."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NEGATIVE = ("oculto", "liso", "ruido")
CASES = (
    "traslacion",
    "giro",
    "presion",
    "deriva",
    "destello",
    "foco",
    "luz",
) + NEGATIVE
METHODS = ["traslacion", "afin", "curva", "elastica"]


def read(name):
    return json.loads((HERE / (name + ".json")).read_text())


def summary(v):
    if len(v) == 0:
        return None
    return {
        "mean": float(np.mean(v)),
        "p95": float(np.quantile(v, 0.95)),
        "bad": int(np.sum(v >= 1)),
    }


def report(hands, weights, case, codec):
    cases = [
        [r for r in hand["rows"] if r[0] == codec and r[1] == case] for hand in hands
    ]
    assert all([r[2] for r in group] == list(range(1, 9)) for group in cases)
    rows = [r for group in cases for r in group]
    selected = [r for r in rows if len(r) > 5]
    assert all(len(r) == (11 if r[3] in ("relieve", "croma") else 5) for r in rows)
    n = len(selected)
    denominator = len(rows)
    status = Counter(r[3] for r in rows)
    result = {
        "n": denominator,
        "reported": n,
        "coverage": n / denominator,
        "status": dict(status),
        "fullHands": sum(all(len(r) > 5 for r in group) for group in cases),
    }
    if case in NEGATIVE:
        result["unsupported"] = n
        return result
    err = np.array([r[5:] for r in selected], float).reshape(-1, 6)
    assert np.all(np.isfinite(err)) and np.all(err >= 0)
    for key, v in zip(METHODS + ["centro", "peor"], err.T, strict=True):
        result[key] = summary(v)
    for key in ("relieve", "croma"):
        result["path_" + key] = summary(
            np.asarray([r[8] for r in selected if r[3] == key])
        )
    result["last"] = summary(np.asarray([r[8] for r in selected if r[2] == 8]))
    result["good"] = int((err[:, 3] < 1).sum())
    result["endToEnd"] = result["good"] / denominator
    result["hands"] = sum(any(len(r) > 5 for r in group) for group in cases)
    result["paired"] = {}
    for key, col in [("traslacion", 5), ("afin", 6)]:
        pairs = np.array(
            [
                [
                    sum(len(r) > 5 for r in group),
                    sum(r[8] - r[col] for r in group if len(r) > 5),
                ]
                for group in cases
            ]
        )
        if n == 0:
            continue
        sums = weights @ pairs
        valid = sums[:, 0] > 0
        diff = sums[valid, 1] / sums[valid, 0]
        result["paired"][key] = {
            "delta": float(pairs[:, 1].sum() / n),
            "draws": len(diff),
            "interval": np.quantile(diff, [0.025, 0.975]).tolist(),
        }
    return result


RECORDS = {
    "Prueba.json": "00d05ca71d17e1ec92238f93db4ad36bf585af587ed5893b60273afb9ad5da42",
    "Piloto.json": "8c6b1ce0fb540091ecb15e6da3249830efd46bb8927ba199f4701ad59ba6b28f",
    "PilotoInicial.json": "63426715029b0ffd49b16a3a5ddbb1fe0639dea05cf051067f6b171faf3e5ef0",
    "Sello.json": "5d0b9c2327fe32475127176c4c8c4bef3c45d50926174e2555dfb99dcf1dae72",
}


def audit():
    assert all(
        sha256((HERE / name).read_bytes()).hexdigest() == digest
        for name, digest in RECORDS.items()
    )
    pilot, initial, test = [read(s) for s in ("Piloto", "PilotoInicial", "Prueba")]
    frozen = read("Sello")
    assert frozen == test["fingerprint"] == pilot["fingerprint"]
    assert all(
        sha256((HERE / name).read_bytes()).hexdigest() == digest
        for name, digest in frozen.items()
    )
    assert pilot["columns"][5:9] == test["columns"][5:9] == METHODS
    assert all(
        a["inputSHA256"] == b["inputSHA256"] and a["h264SHA256"] == b["h264SHA256"]
        for a, b in zip(pilot["hands"], initial["hands"], strict=True)
    )
    assert len(pilot["hands"]) == 12 and len(test["hands"]) == 64
    for k in ("key", "sha", "seed", "inputSHA256"):
        assert len({r[k] for r in pilot["hands"] + test["hands"]}) == 76
    assert sorted(Counter(h["campaign"] for h in test["hands"]).items()) == [
        (161, 32),
        (167, 32),
    ]
    out = {}
    for stage, z in [("pilotoAnterior", initial), ("piloto", pilot), ("prueba", test)]:
        assert all(len(h["rows"]) == 160 for h in z["hands"])
        rng = np.random.default_rng(224032)
        weights = np.zeros((10000, len(z["hands"])), int)
        campaigns = np.asarray([h["campaign"] for h in z["hands"]])
        for c in np.unique(campaigns):
            ids = campaigns == c
            n = int(ids.sum())
            weights[:, ids] = rng.multinomial(n, [1 / n] * n, 10000)
        out[stage] = {}
        for codec in ("base", "h264"):
            stats = {case: report(z["hands"], weights, case, codec) for case in CASES}
            flags = {k: stats[k]["unsupported"] == 0 for k in NEGATIVE}
            for k in ("deriva", "destello", "foco"):
                q = stats[k]
                flags[k] = q["coverage"] >= 0.8 and q["good"] >= 0.95 * q["reported"]
            out[stage][codec] = {"stats": stats, "criteria": flags}
    # Análisis descriptivo tras el cierre. Misma mano, pose y ruta de decisión libre.
    out["matchedCodec"] = {}
    for case in CASES[:-3]:
        pairs = []
        for h in test["hands"]:
            by_codec = [
                [r for r in h["rows"] if r[0] == variant and r[1] == case]
                for variant in ("base", "h264")
            ]
            for a, b in zip(*by_codec, strict=True):
                assert a[2] == b[2]
                if len(a) > 5 and len(b) > 5:
                    pairs.append([a[8], b[8]])
        arr = np.asarray(pairs).reshape(-1, 2)
        out["matchedCodec"][case] = {
            "n": len(arr),
            "base": summary(arr[:, 0]),
            "h264": summary(arr[:, 1]),
        }
    out["eligible"] = all(
        all(arm["criteria"].values()) for arm in out["prueba"].values()
    )
    return out


if __name__ == "__main__":
    result = audit()
    path = HERE / "Resultados.json"
    if not path.exists():
        path.write_text(
            json.dumps(result, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
        )
    saved = read("Resultados")

    # La implementación de álgebra lineal de NumPy puede cambiar los últimos bits.
    def rounded(x):
        if isinstance(x, float):
            return round(x, 8)
        if isinstance(x, dict):
            return {k: rounded(v) for k, v in x.items()}
        if isinstance(x, list):
            return [rounded(v) for v in x]
        return x

    assert rounded(saved) == rounded(result)
    print(
        "224 · comprobadas 64 manos y 10.240 localizaciones o abstenciones. Cumple criterios",
        result["eligible"],
    )
