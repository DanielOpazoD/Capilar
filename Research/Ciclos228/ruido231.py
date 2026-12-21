"""Variabilidad cromática de parches de piel en videos reales, sin fechas de relleno."""

from pathlib import Path
import cv2 as cv
import numpy as np
from rutas228 import ROOT, write
from concurrent.futures import ProcessPoolExecutor


def sample(p):
    cv.setNumThreads(1)
    cap = cv.VideoCapture(str(p))
    seq = []
    try:
        for j in range(800):
            if not cap.grab():
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            if t < 0.25 * len(seq):
                continue
            if len(seq) == 48:
                break
            ok, x = cap.retrieve()
            if not ok:
                break
            seq.append(
                cv.resize(x, (40, 24), interpolation=cv.INTER_AREA)[3:21, 9:31, ::-1]
            )
    finally:
        cap.release()
    if len(seq) < 12:
        return None
    x = np.array(seq, dtype=float) / 255
    # Rejilla del brazo, rango de color amplio. Excluir píxeles recortados y bordes fuertes.
    r, g, b = x.transpose(3, 0, 1, 2)
    ok = (r > b) & (r > g * 0.95) & (g > 0.12) & (r < 0.96) & (b > 0.05)
    valid = ok[2:] & ok[1:-1] & ok[:-2]
    lin = np.where(x < 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    q = 4 * np.log(0.012 + lin)
    # Segundas diferencias para reducir tendencia. La variabilidad incluye biología y movimiento.
    d = np.diff(q, n=2, axis=0) / np.sqrt(6.0)
    keep = valid & (np.abs(d).max(-1) < 0.4)
    a = d[keep]
    if len(a) < 50:
        return None
    v = np.stack([a[:, 1] - a[:, 0], a[:, 1] - a[:, 2]], 1)
    v -= np.median(v, 0)
    sigma = (np.median(abs(v), axis=0) * 1.4826).clip(0.001)
    v = v.clip(-3 * sigma, 3 * sigma)
    return dict(patches=len(v), cov=np.cov(v.T).tolist())


def build():
    from entradas156 import available

    files = [p for p, src, _ in available() if src == "full"]
    assert len(files) == 28
    with ProcessPoolExecutor(2) as pool:
        rows = list(pool.map(sample, files))
    valid = [r for i, r in enumerate(rows) if r and i % 3 != 2]
    cov = np.mean([r["cov"] for r in valid], 0)
    # El eje G-R se corrige con la componente G-B compartida. Encoger hacia cero.
    w = float(np.clip(cov[0, 1] / (cov[1, 1] + 0.0001), -0.75, 0.75))

    def score(group):
        p = np.array([v["cov"] for v in group])
        return dict(
            files=len(p),
            patches=sum(v["patches"] for v in group),
            raw=float(np.sqrt(p[:, 0, 0].mean())),
            corrected=float(
                np.sqrt((p[:, 0, 0] - 2 * w * p[:, 0, 1] + w * w * p[:, 1, 1]).mean())
            ),
        )

    return dict(
        total=len(rows),
        cov=cov.tolist(),
        w=w,
        train=score(valid),
        test=score([r for i, r in enumerate(rows) if r and i % 3 == 2]),
    )


if __name__ == "__main__":
    out = build()
    print(out)
    write(ROOT / "Ruido.json", out)
