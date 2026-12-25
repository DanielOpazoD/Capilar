"""Prueba experimental por pares en unidades de 22 Δlog(R/G), sin imágenes."""

import json
import numpy as np
from anillo568 import A, B, measure
from lotes564 import HERE

release = 4_000_000
t = np.rint(np.arange(361) * 1e6 / 30).astype(int)
gap = np.zeros(len(t), bool)
after = t >= release
sec = (t[after] - release)[:, None] / 1e6
kinds = ["extendida", "curva", "contaminada", "local"]
trials = [
    ("llega", 6.0),
    ("llega", 6.8),
    ("llega", 7.5),
    ("llega", 7.9),
    ("pendiente", 8.5),
    ("detenida", 7.5),
    ("nula", None),
    ("luz", 6.8),
]


def panel(seed):
    rng = np.random.default_rng([568151, seed])
    p = np.vstack([A, B])
    # El ruido y la escena son comunes dentro de cada familia.
    noise = rng.uniform(0.0006, 0.004)
    x = rng.normal(0, noise, (len(t), 21))
    freq = rng.uniform(0.8, 3.9, (1, 3))
    phase = rng.uniform(0, 6.28, (1, 3))
    depth = rng.uniform(0.52, 1.55)
    ambient = (
        rng.uniform(0.012, 0.072) * np.array([1, 0.6, 0.6]) * np.sin(freq * sec + phase)
    )
    curvature = np.sin(sec * freq[:, 0] + phase[:, 1]) * rng.uniform(0.025, 0.09)
    radius = (p[:, 1:] ** 2).sum(1)
    shape = rng.uniform(0.75, 1.4)
    gradient = rng.uniform(-0.24, 0.24, (2,))
    a = depth * (1 + p[:, 1:] @ gradient)
    ramp = rng.uniform(-0.28, 0.28, (2,))
    local = p[:13, 1:] @ ramp
    local -= local.mean()
    for kind in kinds:
        base = x.copy()
        base[after] += ambient @ p.T
        if kind == "curva":
            base[after] += curvature * radius
        for event, d in trials:
            frame = base.copy()
            if d is not None:
                y = 1 - 10 ** (-((sec / d) ** shape))
                if event == "detenida":
                    y = np.minimum(y, 0.895)
                # Media espacial de recuperación normalizada igual a la ley programada.
                y_loc = y + y * (1 - y) * local
                frame[after, :13] -= a[:13] * (1 - y_loc)
                if event == "luz" and kind != "local":
                    # La perturbación luminosa se extiende al anillo, con el mismo gradiente.
                    frame[after, 13:] -= a[13:] * (1 - y)
                elif event != "luz" and kind == "contaminada":
                    # Tres testigos invadidos por el cambio de tejido.
                    frame[after, 13:16] -= 0.38 * a[13:16] * (1 - y)
            frame = np.round(frame, 6)
            if event == "llega" and d == 6.8:
                twin = frame.copy()
            if event == "luz":
                assert np.array_equal(frame[:, :13], twin[:, :13])
                assert np.array_equal(frame, twin) == (kind == "local")
            yield kind, event, d, frame


def score(rows, mode):
    events = [x for x in rows if x["caso"] == "llega"]
    errors = [abs(x[mode] - x["ley"]) for x in events if x[mode] is not None]
    pending = [x for x in rows if x["caso"] == "pendiente"]
    ctrl = {
        c: sum(x[mode] is not None for x in rows if x["caso"] == c)
        for c in ("nula", "detenida", "luz")
    }
    return dict(
        visibles=len(events),
        cifras=len(errors),
        aciertos=sum(e < 0.5 for e in errors),
        mae=np.mean(errors) if errors else None,
        pendientes=len(pending),
        anticipadas=sum(x[mode] is not None for x in pending),
        controles=len(rows) - len(pending) - len(events),
        fp=sum(ctrl.values()),
        detalle=ctrl,
    )


def main():
    allrows = []
    for seed in range(128):
        for kind, event, d, frame in panel(seed):
            row = dict(semilla=seed, campo=kind, caso=event, ley=d)
            for name, correction in [("base", False), ("anillo", True)]:
                out = measure(t, gap, frame[:, :13], frame[:, 13:], release, correction)
                row[name] = out["cruceOptico"]
                row["estado_" + name] = out["estado"]
            allrows.append(row)
    assert len(allrows) == 4096
    res = {
        k: {
            method: score([r for r in allrows if r["campo"] == k], method)
            for method in ("base", "anillo")
        }
        for k in kinds
    }
    (HERE / "Anillo568.json").write_text(
        json.dumps(res, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps(res, ensure_ascii=False))
    import csv

    with (HERE / "Anillo568.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(allrows)


if __name__ == "__main__":
    main()
