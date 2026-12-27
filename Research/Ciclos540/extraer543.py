"""El lector ve los fotogramas. El evaluador geométrico recibe las etiquetas por separado."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json, sys
import numpy as np
from grupos544 import GROUPS, WORK, root
from sensor534 import read


def geometry(x, xy, m, masks, steps):
    # Todos los puntos de una misma celda viajan con la deformación medida.
    frames = np.rint((x[:, 140] + m["onset"] - m["pre"]) * 30).astype(int)
    u = np.rint((xy + 0.5) * masks.shape[2] / 108 - 0.5).astype(int)
    a = np.argmin(abs(frames[:, None] - steps), axis=1)
    pix = masks[
        a[:, None],
        u[:, :, 1].clip(0, masks.shape[1] - 1),
        u[:, :, 0].clip(0, masks.shape[2] - 1),
    ]
    ok = (frames >= steps[0]) & (frames <= steps[-1]) & (x[:, 140] > 0)
    return np.column_stack(
        [ok, (pix <= 2).mean(1), (pix <= 1).mean(1), pix[:, 12], (pix == 3).mean(1)]
    ).astype("f")


def one(s):
    out = WORK / f"data/{s}.npz"
    if out.exists():
        return s
    import torch

    torch.set_num_threads(1)
    from zonas542 import sample

    rows = json.loads((root(s) / f"meta/{s}.json").read_text())
    rng = np.random.default_rng([s, 528])
    pre = int(rng.integers(34, 57))
    post = int(rng.integers(51, 67))
    xs = []
    meta = []
    audit = []
    with np.load(WORK / f"masks/{s}.npz") as z:
        masks = z["masks"]
        steps = z["steps"]
        assert z["sha"] == rows[1]["sha"]
    for r in rows:
        p = root(s) / "clips" / (r["key"] + ".mp4")
        assert sha256(p.read_bytes()).hexdigest() == r["sha"]
        h = round(r["start"] * 30)
        video = read(p, h - pre, h + 150)
        assert len(video[0]) == pre + 151
        a, d, xy = sample(*video)
        m = dict(
            **d,
            **{
                k: r[k]
                for k in "seed key T case limit target fingers motion family glove crf contrast light neighbor".split()
            },
            pre=pre / 30,
            post=post / 30,
        )
        xs.append(a)
        meta.append(m)
        audit.append(geometry(a, xy, m, masks, steps))
    np.savez_compressed(
        out, x=np.stack(xs), meta=json.dumps(meta), audit=np.stack(audit)
    )
    return s


if __name__ == "__main__":
    (WORK / "data").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for i in pool.map(one, [s for k in sys.argv[1:] for s in GROUPS[k]]):
            print(i, flush=True)
