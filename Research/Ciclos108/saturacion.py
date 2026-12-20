"""Intervención tras el seguimiento. Las posiciones, los tiempos y la calidad quedan fijos."""

import sys
import numpy as np
import torch
from campo108 import path, ROOT, extra, read, write
from evidencia108 import sigmoid
from motor108 import fixed, predict
from campo108 import profiles


def transform(raw, gain, channels, ceiling):
    value = raw.copy()
    lifted = np.rint(value[:, :, :, :channels] * gain)
    value[:, :, :, :channels] = np.minimum(255, lifted) if ceiling else lifted
    return value


def assay(k):
    bank = 107
    rows, x, _, _ = profiles(bank)
    rows = [r for r in rows if r["idx"] is not None]
    raw = []
    for r in rows:
        with np.load(path(bank) / "raw" / (r["key"] + ".npz")) as f:
            raw.append(f["x"])
    raw = np.stack(raw).astype("f")
    valid = np.array([r["T"] is not None for r in rows])
    times = np.array([r["T"] or -1 for r in rows])
    nets = fixed(k)[0] if k else None

    def observe(value):
        # Los tres modelos leen 172:175 y 178:244. Verificarlo contra cada red.
        inputs = x.copy()
        inputs[:, :, 172:175] = (
            x[:, :, 172:175]
            + (value[:, 0, :13, :3] - raw[:, 0, :13, :3]).mean(1)[:, None, :] / 128
        )
        for start in range(0, len(inputs), 40):
            sl = slice(start, start + 40)
            inputs[sl, :, 178:] = extra(value[sl])
        if value is raw:
            assert np.allclose(inputs, x, atol=1e-5)
        result = dict(
            red250=float((value[:, 1:5, :127, 0] >= 250).mean()),
            red255=float((value[:, 1:5, :127, 0] >= 255).mean()),
        )
        color = inputs[:, :, 192:].reshape(len(rows), 38, 13, 4)[:, :, :, :3]
        if not nets:
            result["redContrast"] = float(
                abs(color[valid, :4, :, 0] - color[valid, -1:, :, 0]).mean()
            )
            return result
        out = predict(nets, inputs)
        z = sigmoid(out[0][:, :, -1]).mean(1)
        err = abs(times[valid] - np.median(out[3][valid, :, -1], 1))
        if value is raw:
            neg = inputs.copy()
            neg[:, :, :172] = 1
            neg[:, :, 175:178] = 1
            assert all(
                np.allclose(b, c, atol=1e-6)
                for b, c in zip(predict(nets, neg[:8]), [t[:8] for t in out])
            )
        result.update(
            brier=float(((valid - z) ** 2).mean()),
            controlVotes=int((z[~valid] > 0.5).sum()),
            hitVotes=int((z[valid] > 0.5).sum()),
            dateMAE=float(err.mean()),
            dateHits=int((err < 0.5).sum()),
        )
        return result

    summary = dict(
        bank=bank,
        profiles=len(rows),
        recoveries=int(valid.sum()),
        controls=int((~valid).sum()),
        base=observe(raw),
        pairs=[],
    )
    for n in [1, 3]:
        for gain in (1.10, 1.25, 1.50):
            free = observe(transform(raw, gain, n, False))
            clip = observe(transform(raw, gain, n, True))
            summary["pairs"].append(dict(channels=n, gain=gain, free=free, clip=clip))
    write(ROOT / f"r112/Recorte{k}.json", summary)


if __name__ == "__main__":
    torch.set_num_threads(1)
    assay(int(sys.argv[1]))
