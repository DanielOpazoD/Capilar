"""Primer par interpretable geométricamente de cada dirección, sin seleccionar por predicción."""

import numpy as np
import cv2 as cv
import base64, json
from contacto546 import Z, HERE, GROUPS, data
from canales547 import relative, STEPS
from ondas549 import pattern
from sensor534 import read
from relojes545 import Signals


def one(s, local):
    root = Z / "ondas"
    x, raw, d, m = data(s)
    metadata = json.loads((root / f"banco/meta/{s}.json").read_text())
    parts = []
    # Mostrar instantes de la simulación en tiempo verdadero. El lector solo ve el tiempo detectado.
    steps = np.arange(18, round(30 * m[1]["post"]) + 1, 2)
    signals, q, _ = relative(x, raw)
    with np.load(root / f"data/{s}.npz") as f:
        xy = f["xy"]
    for j in [1, 4]:
        r = m[j]
        start = round(metadata[j]["start"] * 30)
        native = read(
            root / f"banco/clips/{r['key']}.mp4", start, start + int(steps[-1])
        )[0]
        frames = []
        weight = local[j, :, 2]
        for k in steps:
            idx = int(
                np.argmin(abs((r["onset"] - r["pre"] + x[j, STEPS, 140]) * 30 - k))
            )
            n = STEPS[idx]
            pts = np.round((xy[j, n] + 0.5) * [1000 / 108, 1000 / 192]).astype(int)
            b, g, red = signals[j, idx].T
            qb, qg, qr = q[j, idx].T
            delta = (red - g) * qr - (1 - qr) * (g + b) * 0.5
            ok = (np.minimum(qb, qg) > 0.35) & (weight > 0)
            field = np.where(ok, np.round((delta * 45).clip(-100, 100)), -200).astype(
                int
            )
            image = cv.imencode(".jpg", native[k], [cv.IMWRITE_JPEG_QUALITY, 82])[1]
            frames.append(
                dict(
                    i=base64.b64encode(image).decode(), p=pts.tolist(), d=field.tolist()
                )
            )
        parts.append(
            dict(
                frames=frames,
                curve=metadata[j]["recovery"][: int(steps[-1]) + 1],
                oc=np.rint(local[j, :, 0] * 100).astype(int).tolist(),
                bl=np.rint(local[j, :, 1] * 100).astype(int).tolist(),
                w=np.rint(weight * 100).astype(int).tolist(),
                onset=round((r["onset"] - r["pre"]) * 30),
            )
        )
    return dict(
        seed=s,
        pattern=pattern(s),
        t=m[1]["T"],
        cap=metadata[1]["recovery"][-1],
        stop=m[4]["limit"],
        steps=steps.tolist(),
        parts=parts,
    )


def run():
    d = Signals(Z / "ondas/test.npz")
    with np.load(Z / "ondas.npz") as f:
        local = f["local"]
    choices = {}
    for j, s in enumerate(GROUPS["ondas"]):
        i = 9 * j + 1
        if pattern(s) in choices or not d.hit[i]:
            continue
        if not d.anatomy[[i, i + 3], 4].all() or any(
            abs(r["onset"] - r["pre"]) > 0.08 for r in [d.m[i], d.m[i + 3]]
        ):
            continue
        choices[pattern(s)] = one(s, local[9 * j : 9 * j + 9])
    assert len(choices) > 0
    (HERE / "Muestras550.json").write_text(json.dumps(choices, separators=(",", ":")))
    print(len(choices), "direcciones")


if __name__ == "__main__":
    run()
