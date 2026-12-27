"""Falsación adicional sobre mapas de luz. No interviene en la estimación ni la calibración."""

import json

import numpy as np
from nivel552 import IX, observations

from camara558 import WORK, J, store
from decision561 import decide
from densidad561 import increments
from lecturas561 import measure
from optica559 import features, load
from paneles558 import HERE, NEW, seeds
from secuencia560 import limits, setdata
from sellar562 import verify_predictions


def transform(s, mode):
    # Repetimos exclusivamente el triplete nulo. Se conservan el seguimiento y el anclaje.
    v = slice(6, 9)
    with np.load(store(s), allow_pickle=False) as f:
        a = f["x"][v].copy()
        raw = f["raw"][v].copy()
    ab = load(s)[1][v]
    bg = np.load(WORK / f"fondo/{s}.npy")[v].copy()
    if mode == "sinFondo":
        bg.fill(0)
    else:
        # Variación suave sobre medias BGR ya decodificadas. El tejido latente sigue sin cambios.
        t = a[:, :, 140]
        wave = 1 - np.exp(-np.maximum(t - 0.6, 0) / 2.50)
        log_gain = wave[:, :, None] * np.array([-0.044, -0.056, 0.006])
        if mode == "localIntensa":
            log_gain *= 2
        gain = np.exp(log_gain)
        raw[:, :, :, :3] = (raw[:, :, :, :3] * gain[:, :, None, :]).clip(0, 255)
        # La ruta de 556 usa también los puntos del pulpejo y las referencias de falange.
        a[:, :, :75] = (
            (a[:, :, :75].reshape(len(a), len(t[0]), 25, 3) * gain[:, :, None, :])
            .clip(0, 255)
            .reshape(*a.shape[:2], 75)
        )
        if mode == "comun":
            a[:, :, 75:99] = (
                (a[:, :, 75:99].reshape(*a.shape[:2], 8, 3) * gain[:, :, None, :])
                .clip(0, 255)
                .reshape(*a.shape[:2], 24)
            )
            for start in [0, 6]:
                bg[:, :, start : start + 3] += log_gain[:, IX[J]] * (
                    bg[:, :, start + 3 : start + 4] > 0
                )
    z = features(a, raw, ab, bg)
    return observations(a, raw, ab), increments(a, raw, ab, z)


def run():
    verify_predictions()
    results = {}
    for g in NEW:
        d = setdata(g)
        i = np.flatnonzero(np.arange(len(d["hands"])) % 9 >= 6)
        sub = dict(ab=d["ab"][i], m=[d["m"][k] for k in i])
        ends = limits(d, 8)[i]
        out = {}
        for mode in ["sinFondo", "comun", "local", "localIntensa"]:
            old, z = zip(*(transform(s, mode) for s in seeds(g)))
            sub["old"] = np.concatenate(old)
            x = measure(sub, np.concatenate(z), ends)
            a = decide(x)
            new = np.isfinite(a["pred"])
            base = np.isfinite(x["original"])
            out[mode] = dict(
                n=len(i),
                base=int(base.sum()),
                propuesta=int(new.sum()),
                nuevos=int((new & ~base).sum()),
                preliminares=int(a["eligible"].sum()),
                maxPuntuacion=float(a["score"].max()),
            )
        results[g] = out
        print(g, {k: v["nuevos"] for k, v in out.items()}, flush=True)
    (HERE / "Estres562.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
