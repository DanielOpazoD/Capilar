"""Desplazamiento de los cruces aparentes al 50 y 90 % del contraste observado."""

import numpy as np
from rutas258 import T, ROOT, write


def cross(y, threshold):
    # La primera observación no equivale al pico de compresión conocido. Este
    # reloj de diagnóstico no reemplaza al T90 del lector.
    x = y[:, :2].mean(1)
    z = (y[:, :-2] + 2 * y[:, 1:-1] + y[:, 2:]) * 0.25
    low = z < (1 - threshold) * x[:, None]
    seen = low[:, 1:] & low[:, :-1]
    j = seen.argmax(1)
    r = np.arange(len(j))
    left = z[r, (j - 1).clip(0)]
    right = z[r, j]
    when = (
        0.5
        + j * 0.25
        + 0.25 * ((left - (1 - threshold) * x) / (left - right).clip(1e-8)).clip(0, 1)
    )
    return np.where((x > 0.10) & seen.any(1) & (j > 0), when, np.nan)


def paired(y, pairs):
    idx = pairs[:, [0, 2]].ravel()
    jdx = pairs[:, [4, 6]].ravel()
    out = {}
    for q in (0.5, 0.9):
        t = cross(y, q)
        delta = t[jdx] - t[idx]
        v = delta[np.isfinite(delta)]
        out[str(q)] = dict(
            pairs=len(idx),
            visible=len(v),
            mean=float(v.mean()),
            mad=float(abs(v).mean()),
            missingStatic=int(np.isnan(t[idx]).sum()),
            missingMotion=int(np.isnan(t[jdx]).sum()),
        )
    return out


def matched(raw, fixed, pairs):
    i = pairs[:, [0, 2]].ravel()
    j = pairs[:, [4, 6]].ravel()
    # Mismo subconjunto para T50 y T90, antes y después de corregir.
    clocks = [cross(y, q) for y in (raw, fixed) for q in (0.50, 0.90)]
    diff = np.stack([t[j] - t[i] for t in clocks], 1)
    keep = np.isfinite(diff).all(1)
    result = dict(n=int(keep.sum()), pairs=len(i))
    for name, v in zip(("before50", "before90", "after50", "after90"), diff[keep].T):
        result[name] = dict(bias=float(v.mean()), mae=float(abs(v).mean()))
    return result


def run():
    p = np.load(T / "dev.npz")["pairs"]
    d = np.load(T / "dev259.npz")
    z = np.load(T / "eje.npy")
    out = {}
    for j, name in enumerate(("center", "outer")):
        for k in ("raw", "fixed"):
            out[name + k] = paired(d[k][:, :, j, 0], p)
    out.update(plain=paired(z[:, :, 0], p), corrected=paired(z[:, :, 1], p))

    for k, r in out.items():
        print(
            k,
            [
                (str(j), v["visible"], round(v["mean"], 3), round(v["mad"], 3))
                for j, v in r.items()
            ],
        )

    out["matched"] = {
        name: matched(d["raw"][:, :, j, 0], d["fixed"][:, :, j, 0], p)
        for j, name in enumerate(("center", "outer"))
    }
    out["matched"]["axis"] = matched(z[:, :, 0], z[:, :, 1], p)
    write(ROOT / "Cruces260.json", out)
    print(out["matched"])


if __name__ == "__main__":
    run()
