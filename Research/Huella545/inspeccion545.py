"""Exploración privada de un video. No estima un tiempo clínico ni exporta contenido al repositorio."""

from pathlib import Path
import sys, json, joblib
import numpy as np
from extraer545 import WORK
from sensor534 import read, anchor
from malla545 import extract, C25
from huella545 import probabilities, support
from gradiente545 import photometry, profiles, radial


def fields(video, model, prior=False):
    _, _, x, y, _, _ = anchor(video[1], video[2])
    a, m, raw, d, pos = extract(*video, manual=(x, y) if prior else None)
    p = probabilities(model, d)
    w = support("huella", p)
    stats = dict(
        center=m["center"],
        prior=m["prior"],
        radius=m["rad"],
        confidence=m["confidence"],
        second=m["second"],
        selected=int((w > 0).sum()),
        release=m["onset"],
        end=float(a[:, 140].max()),
        observed=int(np.sum(a[:, 140] > 0)),
    )
    take = a[:, 140] >= 0.599
    v = raw[take]
    stats.update(
        saturated=float((v[:, :, 2] >= 249).mean()),
        presentC25=int((v[:, C25, 3].min(0) >= 0.35).sum()),
        present169=int((v[:, :, 3].min(0) >= 0.35).sum()),
    )
    measure = photometry(a, raw)
    if measure is not None:
        t, z, usable, _ = measure
        stats.update(
            ready=int((w * usable > 0).sum()),
            t50=[
                float(q) if np.isfinite(q) else None
                for q in radial(z[:, :, 0], t, w * usable)
            ],
        )
    report = profiles(a, raw, p, np.arange(169))[1]
    stats.update(contrast={k: v if np.isfinite(v) else None for k, v in report.items()})
    return stats, a, raw, pos, p


if __name__ == "__main__":
    video = read(Path(sys.argv[1]))
    model = joblib.load(WORK / "spatial.local")
    for k in ["auto", "prior"]:
        stats, a, raw, pos, p = fields(video, model, k == "prior")
        print(k, stats, flush=True)
        np.savez_compressed(
            WORK / f"private-{k}.npz",
            stats=json.dumps(stats),
            x=a,
            raw=raw,
            pos=pos,
            p=p,
        )
