"""Análisis exploratorio de sensibilidad de la selección en desarrollo."""

from unittest.mock import patch
import numpy as np
from calibrar256 import calibrate
from rutas252 import T, ROOT, LAST, DEV, read, write
from regla256 import decide, candidate
from calibrar250 import metrics


def take(a, mask):
    return {k: v[mask] for k, v in a.items()}


def run():
    a = dict(np.load(LAST / "ajuste.npz"))
    data = dict(np.load(T / "gpu.npz"))
    c = np.load(T / "oof254.npy")
    rule = read(ROOT / "Regla256.json")
    t = a["target"]
    report = {}
    keep, date, more, q = decide(a, c, **data, rule=rule)
    # Quitar una campaña de la elección de umbrales. Las redes y los relojes quedan fijos.
    # Es un chequeo de influencia y no un segundo examen independiente.
    for k in DEV:
        valid = a["g"] == k
        f = take(a, ~valid)
        with patch("calibrar256.DEV", tuple(j for j in DEV if j != k)):
            log = calibrate(f, c[~valid], **take(data, ~valid))
        v, w, added, _ = decide(a, c, **data, rule=log["choice"])
        report[str(k)] = dict(
            rule=log["choice"],
            proposed=metrics(t, valid & more, date),
            replay=metrics(t, valid & added, w),
            same=int((valid & more & added).sum()),
        )
    stress = {}
    for shift in [-0.10, 0, 0.15, 0.35, 0.50]:
        ok = candidate(a, c, **data, q=q, param=rule["thresholds"], relax=shift)
        stress[str(shift)] = dict(
            admissions=int(ok.sum()), fp=int((ok & ~np.isfinite(t)).sum())
        )
    write(ROOT / "Estabilidad256.json", dict(byCampaign=report, relax=stress))
    print(stress)


if __name__ == "__main__":
    run()
