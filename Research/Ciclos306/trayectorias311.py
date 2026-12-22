"""Auditoría posterior. Compara desplazamientos de las mismas zonas entre tomas.
Las coordenadas del simulador nunca entran al lector.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "Rastreo311.csv"
MODES = ("neutra", "entera", "fraccion", "deforma", "camara")


def predicted(points, wh, start, origin, plan, mode):
    """Promediar el campo conocido sobre los fotogramas de cada ventana del atlas."""
    from movimiento305 import affine

    w, h = wh
    scale = np.array([w / 144, h / 256])
    idx = np.arange(round((start + 10) * 30))
    rel = idx / 30 - start
    idx = idx[(rel >= 0.46) & (rel < 9.875 - 1e-7)]
    j = np.floor(4 * (idx / 30 - start - 0.375) + 1e-6).astype(int)
    assert set(j) == set(range(38))
    pos = (points[j] + 0.5) * scale - 0.5
    t = idx / 30 - origin
    z = np.maximum(0, t - plan["cameraStart"])[:, None]
    phase = 2 * np.pi * z / plan["motionPeriod"] + plan["motionPhase"]
    amp = (1 - np.exp(-z / 0.34)) * plan["drift"] * (w / 90)
    dx, dy = amp * np.sin(0.89 * phase), 0.7 * amp * np.cos(1.21 * phase)
    if mode == "camara":
        a = np.stack([affine(plan, i - round(30 * origin), w, h) for i in idx])
        u = pos @ a[:, :, :2].transpose(0, 2, 1) + a[:, None, :, 2] - pos
    elif mode == "neutra":
        u = np.zeros_like(pos)
    else:
        if mode == "entera":
            dx, dy = np.rint(dx), np.rint(dy)
        u = np.broadcast_to(np.stack((dx, dy), -1), pos.shape)
        if mode == "deforma":
            # Remap inverso. Recuperar destinos de estos puntos por punto fijo.
            for _ in range(10):
                x, y = np.moveaxis(pos + u, -1, 0)
                u = np.stack(
                    (
                        dx + 0.25 * amp * np.sin(phase + y * 11 / h),
                        dy + 0.13 * amp * np.cos(phase + x * 8 / w),
                    ),
                    -1,
                )
    return np.stack([u[j == i].mean(0) for i in range(38)]) / scale


def fetch(key):
    from mecanica307 import DEST
    from trayectoria306 import decompose

    with np.load(DEST / (key + ".trace")) as f:
        if not f.files:
            return None
        z, s = f["zones"], f["shaft"]
        if "start" in f:
            start = float(f["start"])
        else:
            with np.load(DEST / (key + ".npz")) as data:
                if "start" not in data:
                    return None
                start = float(data["start"][0])
    return start, z[:, :, :2], decompose(z, s)


def generate():
    import cv2 as cv

    from mecanica307 import BASE, jobs

    for group, seed in jobs():
        root = BASE / group / "reto"
        rows = json.loads((root / f"{seed}.json").read_text())
        for i in [0, 1]:
            r = rows[i]
            key = r["key"]
            cap = cv.VideoCapture(str(root / "clips" / (key + ".mp4")))
            wh = int(cap.get(3)), int(cap.get(4))
            cap.release()
            assert wh in [(108, 192), (144, 256)]
            for mode in MODES:
                base = fetch(key if mode in ("neutra", "camara") else key + "-neutra")
                other = fetch(
                    rows[i + 4]["key"] if mode == "camara" else key + "-" + mode
                )
                info = {"seed": seed, "key": key, "mode": mode, "width": wh[0]}
                if base is None or other is None:
                    yield dict(**info, status="ausente")
                    continue
                start, x, dx = base
                b, y, dy = other
                if abs(start - b) > 1e-5:
                    yield dict(**info, status="desfase")
                    continue
                imposed = predicted(x[1:], wh, start, r["start"], r["schedule90"], mode)
                observed = (y[1:] - y[0]) - (x[1:] - x[0])
                err = np.linalg.norm(observed - imposed, axis=-1)
                # Diagnóstico contrafactual sin sustraer el desfase de origen
                # e inestabilidad residual después de centrar cada trayectoria.
                delta = y[1:] - x[1:] - imposed
                same = np.linalg.norm(delta, axis=-1)
                drift = np.linalg.norm(delta - np.median(delta, axis=0), axis=-1)
                loc = np.linalg.norm(dy["local"][1:] - dx["local"][1:], axis=-1)
                yield dict(
                    **info,
                    status="ok",
                    p50=np.median(err),
                    p90=np.quantile(err, 0.9),
                    same=np.median(same),
                    drift=np.median(drift),
                    offset=np.median(np.linalg.norm(y[0] - x[0], axis=-1)),
                    local=np.median(loc),
                    amplitude=np.median(np.linalg.norm(imposed, axis=-1)),
                    support=np.median(dy["support"][1:]),
                )


def summarize():
    if "--exportar" in sys.argv:
        with TABLE.open("w", newline="") as f:
            w = csv.DictWriter(
                f,
                [
                    "seed",
                    "key",
                    "mode",
                    "width",
                    "status",
                    "p50",
                    "p90",
                    "same",
                    "drift",
                    "offset",
                    "local",
                    "amplitude",
                    "support",
                ],
                lineterminator="\n",
            )
            w.writeheader()
            w.writerows(generate())
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    out = {}
    for mode in MODES:
        v = [r for r in rows if r["mode"] == mode]
        assert len({r["key"] for r in v}) == len(v) == 48
        match = [r for r in v if r["status"] == "ok"]
        out[mode] = dict(
            n=len(match),
            shifted=sum(r["status"] == "desfase" for r in v),
            missing=sum(r["status"] == "ausente" for r in v),
            **{
                k: float(np.median([float(r[k]) for r in match]))
                for k in [
                    "p50",
                    "p90",
                    "same",
                    "drift",
                    "offset",
                    "local",
                    "amplitude",
                    "support",
                ]
            },
        )
        print(mode, {k: round(x, 3) for k, x in out[mode].items()})
    (ROOT / "Rastreo311.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    summarize()
