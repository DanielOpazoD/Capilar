"""Perfiles de simulación y compresión de las salidas. El lector solo ve observaciones."""

from pathlib import Path
import numpy as np
import torch, sys
import motor108, motor
from campo108 import read, write, sha
import campo108
from evidencia108 import features, sigmoid

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos114"
HISTORY = list(range(96, 108))
DEV = [109, 110, 111, 113, "estres", "deriva"]
TEST = ["119", "estres", "deriva"]


def saturation(raw):
    # Datos almacenados después de promediar en el espacio y en el tiempo.
    c = raw[:, 1:, :127, :3].astype("f")
    return np.stack(
        [(c >= 250).mean(2), (c >= 254).mean(2), (c <= 5).mean(2)], axis=-1
    ).astype("f")


def data(k, exam=False):
    if exam:
        from campo114 import profiles

        rr, x, v, old = profiles(k)
        base = CACHE / str(k)
        ref = motor.run(85, motor.observations(rr, old, v, old))[0]
        for r in rr:
            r["anchor"] = ref[r["idx"]] if r["idx"] is not None else r["origin"]
        a = motor.observations(rr, x, v, old)
    else:
        rr, a = motor108.dataset(k)
        base = campo108.path(k)
    rows = [r for r in rr if r["idx"] is not None]
    raw = []
    for r in rows:
        with np.load(base / "raw" / (r["key"] + ".npz")) as f:
            raw.append(f["x"])
    return rr, a, saturation(np.stack(raw))


def short(out, a):
    u = features(a, out)
    values = {
        j: u[j]
        for j in (
            "median",
            "center",
            "late",
            "peak",
            "gap",
            "stable",
            "spread",
            "tail",
            "dist",
            "width",
            "safe",
            "support",
            "vote",
            "near",
            "risk",
            "agreement",
            "quality",
            "prior",
            "curve",
            "deficit",
            "scatter",
        )
    }
    z = sigmoid(out[0][:, :, -1])
    values.update(
        families=z.reshape(len(z), 4, 3).mean(2),
        dates=out[3][:, :, -1].reshape(len(z), 4, 3).mean(2),
        bound=out[10][:, :, -1, 1].mean(1),
        noise=abs(out[6]).mean((1, 2, 3)),
    )
    return values


def deep(k, a):
    if k == 116:
        from redlocal import load

        nets = load()
    else:
        nets = motor108.fixed(k)[0]
    out = motor108.predict(nets, a.x)
    u = short(out, a)
    if k == 110:
        _, p, m = motor108.fixed(110)
        u["events"] = m.apply(a, a.anchor, out, p)[0]
        u["score"] = m.candidates(a, out)[2]
    if k == 116:
        u["reliability"] = out[13].mean((1, 2))
    return u


def cache(k, net):
    dest = CACHE / "cache" / str(k)
    dest.mkdir(exist_ok=True, parents=True)
    rr, a, sat = data(k)
    if net == 110:
        np.savez(
            dest / "common.npz",
            v=a.v,
            sat=sat,
            refs=a.x[:, :, 178:192],
            rest=a.x[:, 0, 172:175],
        )
    u = deep(net, a)
    if net == 110:
        events = u.pop("events")
        for r in rr:
            r["graph"] = events[r["idx"]] if r["idx"] is not None else r["origin"]
        write(dest / "rows.json", rr)
    np.savez(dest / f"{net}.npz", **u)
    print(k, net, len(a.x), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for n in sys.argv[1:]:
        for k in DEV + HISTORY:
            cache(k, int(n))
