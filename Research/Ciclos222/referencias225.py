"""Prueba de sensibilidad en desarrollo, intervención solo en la rama nueva."""

import torch
import numpy as np
from inferir223 import infer
from optica225 import predict
from rutas222 import T, ROOT, write, DEV
from reloj178 import summary
from train223 import reference


def run():
    d = dict(np.load(T / "dev.npz"))
    ids = np.concatenate([np.flatnonzero(d["g"] == k)[::15] for k in DEV])
    d = {k: v[ids] for k, v in d.items()}
    x = d["x"]

    def run_arm(u, n):
        ok, date, _ = predict(
            u, n, *(d[k] for k in ["b", "when", "s", "clocks", "z", "t2"])
        )
        return ok, date, summary(n.mean(1)[:, :39])[2], 1 - n.mean(1)[:, 38]

    ok, v, med, p = run_arm(x, d["net"])
    out = {"total": len(x), "original": int(ok.sum())}
    tissue = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    refs = x[:, :, :14].reshape(len(x), 38, 2, 7)
    _, weight = reference(torch.tensor(tissue), torch.tensor(refs))
    z = np.median(tissue[:, :, :5, 1] - tissue[:, :, :5, 0], 2)
    z -= z.mean(1, keepdims=True)
    for i, lab in enumerate(["halo", "falange"]):
        y = x.copy()
        y[:, :, 7 * i : 7 * i + 3] = 0
        q, w, m, h = run_arm(y, infer(y))
        dot = refs[:, :, i, 1] - refs[:, :, i, 0]
        beta = (dot * z).mean(1) / (0.001 + (z * z).mean(1))
        out[lab] = dict(
            medianProjection=float(np.median(beta)),
            meanWeight=float(weight[:, :, i].mean()),
            meanProbChange=float(abs(h - p).mean()),
            medianDateChange=float(np.median(abs(m - med))),
            large=int((abs(m - med) >= 0.5).sum()),
            gained=int((q & ~ok).sum()),
            lost=int((ok & ~q).sum()),
            joint=int((ok & q).sum()),
            issuedMAE=float(abs(w - v)[ok & q].mean()) if (ok & q).any() else None,
        )
    return out


if __name__ == "__main__":
    torch.set_num_threads(1)
    out = run()
    write(ROOT / "Referencias.json", out)
    print(out)
