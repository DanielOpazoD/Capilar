"""Auditoría de las medidas sin necesitar los videos."""

from pathlib import Path
import sys, json
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "captura"))
from auditar262 import pairs, contrasts, tracked, change


def summary(v):
    z = tracked(dict(v, signals=v["signals"][:, :, :4]))
    out = dict(
        frames=z["frames"],
        admitted=z["admitted"],
        p90=z["p90Pixels"],
        windows=z["windows"],
        bridged=v["bridges"].sum((0, 1)).tolist(),
        region=z["centroAnillo"],
    )
    ctr = contrasts(v["signals"])[..., 2]
    values = []
    for u, t in zip(ctr, v["pts"]):
        w = pairs(t)
        ref, fixed, adaptive = [change(u[:, i : i + 1], w)[:, 0] for i in (2, 4, 5)]
        ok = np.isfinite(ref + fixed + adaptive)
        if ok.any():
            values.extend(zip((fixed - ref)[ok], (adaptive - ref)[ok]))
    if len(values):
        x, y = np.array(values).T
        out["color"] = dict(
            windows=len(x),
            gain=float(x @ y / (x @ x)) if x @ x > 1e-14 else None,
            error=float(abs(x - y).mean()),
            input=float(abs(x).mean()),
        )
    else:
        out["color"] = dict(windows=0)
    return out


if __name__ == "__main__":
    with (
        np.load(HERE / "Trayectorias.npz") as v,
        np.load(HERE.parent / "captura/Seguimiento.npz") as base,
    ):
        assert v["pts"].shape == (18, 60)
        np.testing.assert_array_equal(v["pts"], base["pts"])
        np.testing.assert_array_equal(v["signals"][:, :, :2], base["signals"][:, :, :2])
        r = summary(dict(v))
        print(json.dumps(r, indent=1, allow_nan=False))
        name = HERE / "Respuesta.json"
        if not name.exists():
            name.write_text(json.dumps(r, indent=1, allow_nan=False) + "\n")
        assert r == json.loads(name.read_text())
