"""Intervención pareada sobre el rojo, tras el registro. No se cambia la verdad temporal."""

import numpy as np, torch
from datos114 import ROOT, CACHE, read, write, saturation, deep
import motor108
from campo108 import path, extra
from types import SimpleNamespace
from r115.calidad import quality


def measures(raw, obs, keep, t, model):
    result = []
    for gain in (1.10, 1.25, 1.50):
        pair = []
        for clip in (False, True):
            v = raw.copy()
            v[:, :, :, 0] = np.rint(v[:, :, :, 0] * gain)
            if clip:
                v[:, :, :, 0] = np.minimum(v[:, :, :, 0], 255.0)
            x = obs.x.copy()
            x[:, :, 172:175] += (v[:, 0, :13, :3] - raw[:, 0, :13, :3]).mean(1)[
                :, None, :
            ] / 128
            for j in range(0, len(x), 32):
                sl = slice(j, j + 32)
                x[sl, :, 178:] = extra(v[sl])
            a = SimpleNamespace(x=x, v=obs.v, start=obs.start, anchor=obs.anchor)
            u = deep(model, a)
            pair.append((u["late"], u["curve"][:, -1]))
        near, clipped, bottom, alert, severe = quality(saturation(v))
        delta = abs(pair[1][0] - pair[0][0])
        out = {}
        for name, mask in [
            ("all", keep),
            ("alert", alert & keep),
            ("other", ~alert & keep),
        ]:
            m = mask & (t > 0)
            n = mask & (t < 0)
            out[name] = dict(
                positives=int(m.sum()),
                controls=int(n.sum()),
                datesChanged=int((delta[m] >= 0.5).sum()),
                meanChange=float(delta[m].mean()) if m.any() else None,
                mae=[
                    float(abs(p[0][m] - t[m]).mean()) if m.any() else None for p in pair
                ],
                controlVotes=[int((p[1][n] > 0.5).sum()) for p in pair],
            )
        result.append(dict(gain=gain, data=out))
        print(model, gain, out, flush=True)
    return result


if __name__ == "__main__":
    import sys

    torch.set_num_threads(1)
    model = int(sys.argv[1])
    rr, a = motor108.dataset(113)
    raw = []
    for r in rr:
        if r["idx"] is None:
            continue
        with np.load(path(113) / "raw" / (r["key"] + ".npz")) as f:
            raw.append(f["x"])
    t = np.array([r["T"] or -1 for r in rr if r["idx"] is not None])
    result = measures(np.stack(raw).astype("f"), a, np.ones(len(t), bool), t, model)
    write(ROOT / f"r115/Recorte{model}.json", result)
