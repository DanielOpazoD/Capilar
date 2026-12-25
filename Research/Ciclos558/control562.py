"""Auditoría ajena a la decisión. Geometría del fondo y error de la reconstrucción contrafactual."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from camara558 import WORK, T, bank, prev, source, start, tiles, times
from lecturas561 import panel
from optica559 import ambient, load
from paneles558 import HERE, NEW, seeds
from referencia559 import hue, reference
from secuencia560 import clip, limits


def audit(s):
    # Solo después del registro de predicciones. Las máscaras nunca llegan al lector.
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())
    with np.load(source(s) / f"masks/{s}.npz") as f:
        mask = f["masks"]
        steps = f["steps"]
        assert str(f["sha"]) == rows[1]["sha"]
    _, _, m = load(s)
    bg = np.load(WORK / f"fondo/{s}.npy")
    ag = ambient(bg)[1]
    pre = round(30 * times(s)[0])
    res = []
    for j, (r, meta) in enumerate(zip(rows, m, strict=True)):
        video = prev.frames(
            bank(s) / "clips" / (r["key"] + ".mp4"),
            round(r["start"] * 30) - pre,
            pre + 241,
        )
        take, valid, x, y = tiles(video, meta, support=True)
        idx = np.rint((T + meta["onset"]) * 30).astype(int) - pre
        visible = idx <= 240
        np.testing.assert_allclose(take[visible], bg[j, visible], atol=1e-5)
        on = (ag[j] > 0) & visible
        selected = valid & on[:, None]
        k = abs(steps[None, :] - idx[:, None]).argmin(1)
        # Para cada parche contar si alguno de los 25 puntos centrales toca el atlas cutáneo.
        touched = np.full(selected.shape, 4, dtype="uint8")
        for a in range(-2, 3):
            for b in range(-2, 3):
                xx = np.rint((x + a + 0.5) * mask.shape[2] / 108 - 0.5).astype(int)
                yy = np.rint((y + b + 0.5) * mask.shape[1] / 192 - 0.5).astype(int)
                touched = np.minimum(touched, mask[k[:, None], yy, xx])
        res.append(
            [
                visible.sum(),
                on.sum(),
                selected.sum(),
                (selected & (touched <= 1)).sum(),
                (selected & (touched <= 2)).sum(),
                (selected & (touched == 3)).sum(),
            ]
        )
    return np.asarray(res)


def optics(name):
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
    valid &= observed[twin, np.rint((wanted - 0.4) * 5).astype(int).clip(0, len(T) - 1)]
    raw = hue(z[:, :, 36:39])
    ghost = np.stack([np.interp(w, T, raw[j]) for w, j in zip(wanted, twin)])
    ghost -= ghost[:, 1:2]
    valid &= valid[:, 1:2].copy()
    valid &= T[None, :] >= 1.0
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
