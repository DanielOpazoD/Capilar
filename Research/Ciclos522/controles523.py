"""Intervenciones diagnósticas en 8 redes con atención. No cambian los pesos guardados."""

import torch
import numpy as np
from inferir525 import load
from datos512 import feature
from train525 import spatial
from intervenciones522 import act


@torch.inference_mode()
def probe(x):
    z = torch.from_numpy(feature(x))
    mask = spatial(z)[1]
    block = torch.arange(25).reshape(5, 5)
    prior = (1.0 / (1 + ((block // 5 - 2) ** 2 + (block % 5 - 2) ** 2) * 0.12)).reshape(
        1, 1, 25, 1
    )
    out = []
    obs = []
    for i in (4, 5, 6, 7, 12, 13, 14, 15):
        m = load(i)
        # Intervenir solo la ponderación del mismo modelo, sin volver a entrenar.
        hidden = []
        hook = m.cell.register_forward_hook(
            lambda module, args, result: hidden.append(result)
        )
        try:
            reg, clean, w, logits, _ = m.pool(z)
        finally:
            hook.remove()
        obs.append(w.numpy())
        q = 0.03 + 0.97 * logits.softmax(-1)[..., :1].square()

        def change(weight):
            v = weight * mask
            v = v / v.sum(2, keepdim=True).clamp_min(1e-6)
            pooled = (torch.cat((hidden[0], clean), -1) * v).sum(2)
            return torch.cat((pooled, reg[..., -1:]), -1)

        # Variables globales puestas a su media de entrenamiento.
        a = ((z[:, :, :248] - m.center[:248]) / m.scale[:248]).clamp(-5, 5)
        features = torch.cat(
            [
                torch.cat((g, r), -1)
                for g, r in [
                    (a, reg),
                    (a, change(q.roll(12, 2))),
                    (a, change(prior)),
                    (a, change(torch.ones_like(q))),
                    (torch.zeros_like(a), reg),
                    (a, torch.zeros_like(reg)),
                ]
            ],
            0,
        )
        h = m.cells(m.inp(features))[0]
        t = h[:, 15]
        fixed = m.clock(torch.cat((t, h[:, 10:16].mean(1), t - h[:, 12]), 1))
        out.append((fixed[:, 1:].softmax(-1) @ m.bins).reshape(6, len(x)).numpy())
    return np.mean(out, axis=0), np.mean(obs, axis=0)


def rotate(x):
    a = x.copy()
    regions = a[:, :, 248:348].reshape(len(x), 19, 5, 5, 4)
    regions[:] = np.rot90(regions, axes=(2, 3)).copy()
    return a


def audit(x, rows=None):
    out = []
    for start in range(0, len(x), 50):
        batch = x[start : start + 50]
        t, w = probe(batch)
        u, v = probe(rotate(batch))
        rot = np.rot90(w.reshape(len(batch), 19, 5, 5), axes=(2, 3)).reshape(w.shape)
        shock, _ = act(batch, "banda")
        b, _ = probe(shock)
        for j in range(len(batch)):
            if not w[j].any():
                continue
            out.append(
                (
                    start + j,
                    t[:, j],
                    b[:, j],
                    abs(u[0, j] - t[0, j]),
                    abs(rot[j] - v[j]).sum(1).mean() / 2,
                )
            )
    if not out:
        return dict(n=0)
    idx, tt, bb, dt, dw = zip(*out, strict=True)
    tt = np.stack(tt)
    bb = np.stack(bb)
    report = dict(
        n=len(out),
        modes=["aprendido", "permutado", "centro", "uniforme", "sinGlobal", "sinLocal"],
        rotationClockShift=float(np.mean(dt)),
        rotationDistance=float(np.mean(dw)),
        bandShift=np.abs(tt - bb).mean(0).tolist(),
    )
    if rows:
        truth = np.array([rows[i]["T"] or 0 for i in idx])
        ok = (truth >= 7) & (truth <= 8.5)
        report.update(
            nTimed=int(ok.sum()),
            mae=abs(tt[ok] - truth[ok, None]).mean(0).tolist(),
            bandMAE=abs(bb[ok] - truth[ok, None]).mean(0).tolist(),
        )
    return report
