"""Alterar solo el futuro en la señal de seguimiento y en las imágenes de color.

Cada mutación comienza después de un cierre. Se comparan incluso el origen de la
retirada y la referencia de reposo, sin condicionar a que el resto de la toma
permita una lectura completa.
"""

import json
from unittest.mock import patch

import numpy as np

import causal198 as c
from contraste198 import BANK, OUT, select


def transformar(x, axis):
    if axis == "camera":
        return np.roll(x, 7, axis=2)
    if axis == "light":
        return np.clip(x.astype("f") * 1.3 + 9, 0, 255).astype(x.dtype)
    y = x.copy()
    y[..., 1] = np.clip(y[..., 1].astype("f") - 17, 0, 255)
    return y


def check(r, axis):
    file = BANK / "reto/clips" / (r["key"] + ".mp4")
    a = c.atlas80
    t, x = a.decode(file)
    state, reason = c.seguimiento(t, x)
    assert state is not None, reason
    seg, p, _y, _z, _vis = state
    cutoff = np.searchsorted(t, seg["confirmed"], side="right")
    assert c.retirada(t[:cutoff], x[:cutoff]) == seg
    frames = a.windows(file, seg)
    raw = a.extract(file, seg, p)
    with np.load(OUT / (r["key"] + ".npz")) as f:
        np.testing.assert_array_equal(raw, f["raw"])
    future = transformar(x, axis)
    images = transformar(frames, axis)
    maximum = 0.0
    sensible = 0
    for i, close in enumerate(seg["start"] + c.CLOSE):
        j = int(np.searchsorted(t, close - 1e-8))
        assert c.retirada(t[:j], x[:j]) == seg
        sub = x.copy()
        sub[j:] = future[j:]
        assert c.retirada(t, sub) == seg
        sample = sub[c.calendario(t, seg)]
        zz, _ = a.run(c.tracker(), sample[None])
        current = c.coordenadas(sample, zz[0])
        np.testing.assert_array_equal(current["xy"][: 15 + i], p["xy"][: 15 + i])
        np.testing.assert_array_equal(current["origin"], p["origin"])
        variant = frames.copy()
        variant[i + 2 :] = images[i + 2 :]
        with patch.object(a, "windows", return_value=variant):
            result = a.extract(file, seg, current)
        delta = abs(raw.astype("f") - result.astype("f"))
        maximum = max(maximum, float(delta[: i + 2].max()))
        sensible += int((delta[i + 2 :] > 0).any())
    assert sensible == 37 and maximum == 0
    return {
        "seed": r["seed"],
        "key": r["key"],
        "intervention": axis,
        "cuts": len(c.CLOSE),
        "controls": sensible,
        "maximum": maximum,
    }


def main():
    rows, _ = select()
    reports = []
    for j, axis in enumerate(["camera", "light", "green"]):
        report = check(rows[32 * j], axis)
        print(report, flush=True)
        reports.append(report)
    (OUT / "Prefijos.json").write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
