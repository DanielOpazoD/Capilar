"""Reloj óptico de prueba en localizaciones materiales. Solo requiere NumPy para la auditoría."""

from pathlib import Path
import json, sys
import numpy as np

root = Path(__file__).resolve().parent


def estimate(z):
    # No rellenar huecos largos. Retirada en el tiempo cero, reposo en el primer cuadro.
    if not np.isfinite(z[:2]).all():
        return None
    d = z[1:] - z[0]
    y = d[:, :1] - d[:, 1:]
    if not (y[0] > 0.08).all():
        return None
    residual = y / y[0]
    axis = np.arange(len(residual)) / 12
    valid = np.isfinite(y[:, 0])
    centers = []
    windows = []
    for u in np.arange(0.25, 9.76, 0.25):
        w = (abs(axis - u) <= 0.25) & valid
        if w.sum() < 5:
            continue
        centers.append(u)
        windows.append(np.median(residual[w], 0))
    if len(centers) < 14:
        return None
    times = np.asarray(centers)
    bands = np.asarray(windows)
    tail = bands[times >= 8.5]
    if len(tail) < 4 or np.quantile(tail, 0.75, axis=0).max() >= 0.085:
        return None
    mid = bands.mean(1)
    choices = np.where((mid[:-1] > 0.10) & (mid[1:] <= 0.10))[0]
    if not len(choices):
        return None
    j = choices[-1]
    if times[j + 1] - times[j] > 0.51 or times[j] - times[choices[0]] > 0.75:
        return None
    if np.any(mid[j + 1 :] > 0.14) or np.ptp(bands[j : j + 2], axis=1).max() > 0.07:
        return None
    return float(np.interp(0.10, mid[[j + 1, j]], times[[j + 1, j]]))


def evaluate(data, truth):
    # mano, oclusión, estado, cuadro, rastreador, zona
    assert data.shape == (len(truth), 2, 2, 122, 2, 3)
    report = {}
    for j, name in enumerate(["plano", "curvo"]):
        for k, arm in [(0, "visible"), (1, "guante")]:
            block = data[:, k, :, :, j]
            outcomes = [[estimate(v) for v in row] for row in block]
            errs = [abs(v[0] - t) for t, v in zip(truth, outcomes) if v[0] is not None]
            report[name + "_" + arm] = dict(
                hands=len(block),
                valid=len(errs),
                hit=int((np.array(errs) < 0.50).sum()),
                mae=float(np.mean(errs)) if errs else None,
                fp=sum(v[1] is not None for v in outcomes),
                hiddenAccepted=int(np.isfinite(block[:, :, 50:58, 0]).sum())
                if k
                else 0,
            )
    return report


if __name__ == "__main__":
    name = root / "Registros.npz"
    if len(sys.argv) > 1:
        src = Path(sys.argv[1])
        pilot = "--piloto" in sys.argv
        files = range(278001, 278007) if pilot else range(278101, 278125)
        arrays = [dict(np.load(src / f"{j}.npz")) for j in files]
        x = np.stack([a["data"] for a in arrays])
        y = np.array([a["t"] for a in arrays])
        if pilot:
            print(evaluate(x, y))
            sys.exit()
        np.savez_compressed(name, x=x, y=y)
    with np.load(name) as f:
        out = evaluate(f["x"], f["y"])
    target = root / "Resultados.json"
    if not target.exists():
        target.write_text(json.dumps(out, allow_nan=False, indent=1) + "\n")
    assert out == json.loads(target.read_text())
    print(out)
