"""Diagnóstico de intervención posterior al cierre, sin acceso a las decisiones."""

import numpy as np
import torch
from datos512 import feature
from intervenciones522 import act
from inferir525 import load


@torch.inference_mode()
def response(x):
    z = torch.from_numpy(feature(x))
    w = []
    t = []
    p = []
    for i in range(16):
        m = load(i)
        _, time, _, weight, logits, _ = m(z, True)
        t.append((time[:, 0].softmax(-1) @ m.bins).numpy())
        w.append(weight.numpy())
        p.append(logits.softmax(-1)[..., 0].numpy())

    def group(a):
        return np.stack(a).reshape(4, 4, *a[0].shape).mean(1)

    return group(w), group(t), group(p)


def audit(x):
    kinds = ("banda", "parpadeo", "intercambio", "sinZona")
    stats = {k: [] for k in kinds}
    for start in range(0, len(x), 50):
        batch = x[start : start + 50]
        w, t, p = response(batch)
        for k in kinds:
            v, mask = act(batch, k)
            ww, tt, pp = response(v)
            if k == "sinZona":
                assert not ww[:, mask].any()
            ok = mask.any((1, 2)) & (w[:, :, 12:16].sum((2, 3)).min(0) > 0)

            def weighted(a):
                return (a * mask).sum((2, 3)) / mask.sum((1, 2)).clip(1)

            stats[k].append(
                np.stack(
                    [weighted(w), weighted(ww), weighted(p), weighted(pp), abs(tt - t)],
                    -1,
                )[:, ok]
            )
    out = {}
    for k, items in stats.items():
        mat = np.concatenate(items, 1)
        out[k] = {"n": mat.shape[1], "arms": []}
        for a in mat:
            values = dict(
                zip(
                    ["before", "after", "cleanBefore", "cleanAfter", "shift"],
                    a.mean(0).tolist(),
                    strict=True,
                )
            )
            out[k]["arms"].append(
                dict(**values, reduced=int((a[:, 1] < a[:, 0] - 1e-5).sum()))
            )
    return out
