"""Auditoría ajena a la decisión. Geometría del fondo y error de la reconstrucción contrafactual."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from camara558 import WORK, T, start

# Corrección posterior a las predicciones. El original sellado conserva el error de difusión de índices.
from control562 import audit
from lecturas561 import panel
from paneles558 import HERE, NEW, seeds
from referencia559 import hue, reference
from secuencia560 import clip, limits


def optics(name, *, conditional=False):
    d, x = panel(name)
    z = clip(x[:, :, :60], limits(d, 8))
    row = np.arange(len(z))
    twin = (row // 9) * 9 + 6 + row % 3
    xy = np.array([m["center"] for m in d["m"]]) * [108, 192]
    aligned = np.linalg.norm(xy - xy[twin], axis=1) < 5
    delta = d["dt"][twin] - d["dt"]
    aligned &= abs(delta) < 0.13
    observed = (z[:, :, 59] > 0) & (z[:, :, 51] > 0.04)
    wanted = T[None, :] + delta[:, None]
    # Nunca comparar con una muestra extrapolada del gemelo de auditoría.
    valid = aligned[:, None] & observed & (row < twin)[:, None]
    valid &= (wanted >= 0.4 - 1e-5) & (
        wanted <= np.minimum(8, limits(d, 8)[twin, None]) + 1e-5
    )
    valid &= observed[
        twin[:, None], np.rint((wanted - 0.4) * 5).astype(int).clip(0, len(T) - 1)
    ]
    raw = hue(z[:, :, 36:39])
    ghost = np.stack([np.interp(w, T, raw[j]) for w, j in zip(wanted, twin)])
    ghost -= ghost[:, 1:2]
    valid &= valid[:, 1:2].copy()
    valid &= T[None, :] >= 1.0
    if conditional and name not in NEW:
        from lecturas561 import potential
        from secuencia560 import predict

        q = np.median(potential(clip(x, limits(d, 8)))[:, :, :, 8], axis=2)
        r = np.median(predict(z)[:, :, 8:, 8], axis=2)
    else:
        with np.load(WORK / f"salidas/{name}-8.npz", allow_pickle=False) as f:
            q = f["nuisanceSeries"]
            r = f["firstSeries"]
    columns = {
        "sinCorreccion": 0.0,
        "falange": hue(z[:, :, 39:42]),
        "escena": hue(z[:, :, 42:45]),
        "transferencia": hue(reference(z)),
        "inicial": r - r[:, 1:2],
        "refuerzo": q - q[:, 1:2],
    }

    if conditional:
        columns["condicional"] = np.where(
            z[:, :, 45] > 0, columns["refuerzo"], columns["falange"]
        )

    def summary(a):
        keep = a.any(1)

        def mean(x):
            m = (a * abs(ghost - x)).sum(1) / a.sum(1).clip(1)
            return float(m[keep].mean()) if keep.any() else None

        return dict(
            archivos=int(keep.sum()),
            manos=int(len(np.unique(d["hands"][keep]))),
            muestras=int(a.sum()),
            errores={k: mean(x) for k, x in columns.items()},
        )

    return {
        "todos": summary(valid),
        "fondoDisponible": summary(valid & (z[:, :, 45] > 0)),
        "sinFondo": summary(valid & (z[:, :, 45] == 0)),
    }


def run():
    from sellar562 import verify_predictions

    verify_predictions()
    with ProcessPoolExecutor(4, initializer=start) as pool:
        out = {}
        for name in NEW:
            values = np.concatenate(list(pool.map(audit, seeds(name))))
            a = dict(
                zip(
                    ["total", "conFondo", "parches", "huella", "objetivo", "vecino"],
                    map(int, values.sum(0)),
                )
            )
            a["ninguna"] = int((values[:, 1] == 0).sum())
            a["mayoria"] = int((2 * values[:, 1] > values[:, 0]).sum())
            a["archivos"] = len(values)
            out[name] = dict(geometria=a, contrafactual=optics(name))
            print(name, a, flush=True)
        (HERE / "Optica562.json").write_text(
            json.dumps(out, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    run()
