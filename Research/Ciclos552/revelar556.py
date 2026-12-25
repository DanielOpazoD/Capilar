"""Revelar las referencias solo cuando se hayan registrado las 16 predicciones por panel y ventana."""

import json

import numpy as np

from archivo556 import clip, dataset
from campos552 import HERE, SETS, TEST, WORK, bank
from estres555 import challenge, twins
from nivel552 import T, regional
from politica556 import MODES, digest, verify
from verdad556 import optical, truth

OUT = WORK / "salidas"


def check():
    verify()
    for k in TEST:
        record = json.loads((OUT / f"{k}.json").read_text())
        for mode in MODES:
            assert record[mode] == digest(OUT / f"{k}-{mode}.npz")
    # Resúmenes de tiempo aprendidos solo sobre desarrollo.
    ts = [
        json.loads((bank(s) / f"meta/{s}.json").read_text())[0]["T"]
        for s in SETS["entrena"]
    ]
    assert min(ts) > 0
    return np.asarray(ts)


def forecast(z, end, raw, finish, usable):
    x, w = regional(z)
    mask = (T[None, :, None] >= end[:, None, None] - 0.20 - 1e-5) & (w > 0)
    mass = w * mask
    hold = (x * mass).sum(1) / mass.sum(1).clip(0.01)
    ok = usable & (mass.sum(1) > 0.1)
    nearest = abs(hold - finish)
    predicted = abs(raw - finish)
    return dict(zoneMask=ok, zoneHold=nearest, zonePred=predicted)


def reveal(k, prior):
    d = dataset(k)
    finish, usable = optical(d["z"])
    arrays = {}
    for mode in MODES:
        with np.load(OUT / f"{k}-{mode}.npz", allow_pickle=False) as f:
            v = {key: f[key] for key in f.files if key not in ("features", "hands")}
            assert np.array_equal(f["hands"], d["hands"])
        v.update(truth(d, mode))
        assert np.all(v["end"] <= 8.00001)
        v.update(forecast(clip(d, mode), v["end"], v["forecastZones"], finish, usable))
        v["fixed"] = np.repeat(np.median(prior), len(v["y"]))
        v["timeOnly"] = np.array(
            [
                np.median(prior[prior <= u + 1e-6]) if (prior <= u + 1e-6).any() else 0
                for u in v["end"]
            ]
        )
        v["base"] = v["base"][:, [0, 12]]
        if mode == "corto":
            old = np.isfinite(v["base"][:, 0])
            np.testing.assert_array_equal(v["pred"][old], v["base"][old, 0])
        for key, a in v.items():
            assert a.dtype.kind != "O", key
            arrays[mode + "_" + key] = a
    print("Auditoría de señales", k, flush=True)
    stress = challenge(d)
    if k == "pausa":
        stress.update(twins(d))
        durations = []
        for s in SETS[k]:
            a = json.loads((bank(s) / f"meta/{s}.json").read_text())
            first = np.flatnonzero(np.asarray(a[0]["recovery"]) != a[3]["recovery"])[0]
            durations.append((first - 1) / 30)
        stress["gemelos"] = np.array(durations)
    path = HERE / f"Repetir-{k}.npz"
    np.savez_compressed(path, **arrays, **stress)
    return digest(path)


if __name__ == "__main__":
    prior = check()
    out = dict(
        sello=digest(HERE / "Sello556.json"),
        previos={k: json.loads((OUT / f"{k}.json").read_text()) for k in TEST},
    )
    out["tablas"] = {k: reveal(k, prior) for k in TEST}
    (HERE / "Registro556.json").write_text(json.dumps(out, indent=2) + "\n")
