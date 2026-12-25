"""Efecto de admitir una ventana futura en el contraste y en el tiempo estimado."""

from collections import defaultdict
import torch
import numpy as np
from datos512 import feature
from train525 import spatial
from inferir525 import load
from restaurar519 import pair_indices


def paired(d):
    # Respetar la unidad independiente, incluyendo las codificaciones de cada mano.
    h = np.array([np.mean(d[k], axis=0) for k in sorted(d)])
    rng = np.random.default_rng(524)
    res = h[rng.integers(len(h), size=(10000, len(h)))].mean(1)
    return dict(
        hands=len(h),
        mean=h.mean(0).tolist(),
        ci=np.percentile(res, [2.5, 97.5], axis=0).T.tolist(),
    )


@torch.inference_mode()
def audit(rows, x):
    out = {}
    pairs = list(pair_indices(rows))
    raw = torch.from_numpy(feature(x))
    for level in [18, 28]:
        diff = defaultdict(list)
        count = 0
        sub = [
            (a, b)
            for a, b in pairs
            if rows[b]["crf"] == level and rows[a]["valid"] and rows[b]["valid"]
        ]
        for i in range(0, len(sub), 40):
            r, s = zip(*sub[i : i + 40], strict=True)
            y, ok = spatial(raw[list(r)])
            z = raw[list(s)]
            obs, mask = spatial(z)
            mask = mask & ok
            estimates = [obs]
            for arm in range(4):
                estimates.append(
                    torch.stack([load(arm * 4 + j).pool(z)[1] for j in range(4)]).mean(
                        0
                    )
                )
            errors = (torch.stack(estimates, -1) - y[..., None]).abs().mean(3) / 50
            for j, b in enumerate(s):
                seen = mask[j].squeeze(-1)
                if not seen.any():
                    continue
                m = errors[j][seen].double().mean(0).numpy()
                diff[rows[b]["seed"]].append(
                    [*m, m[1:].mean() - m[0], m[3:].mean() - m[1:3].mean()]
                )
                count += 1
        out[str(level)] = dict(
            n=count,
            fields=[
                "observed",
                "uniformPast",
                "trustPast",
                "uniformBoth",
                "trustBoth",
                "restoredMinusObserved",
                "bothMinusPast",
            ],
            **paired(diff),
        )
    times = defaultdict(list)
    for r in rows:
        t = r["T"] or 0
        if r["valid"] and 7 <= t <= 8.5:
            p = [abs(v[3] - t) for v in r["red"]["arms"]]
            m = [abs(r[k]["point"] - t) for k in ("seq", "geo", "red")]
            times[r["seed"]].append(
                [
                    *m,
                    *p,
                    m[2] - m[1],
                    (p[1] + p[3] - p[0] - p[2]) / 2,
                    (p[2] + p[3] - p[0] - p[1]) / 2,
                ]
            )
    out["timing"] = dict(
        n=sum(map(len, times.values())),
        fields=[
            "512",
            "517",
            "525",
            "uniformPast",
            "trustPast",
            "uniformBoth",
            "trustBoth",
            "525minus517",
            "weightEffect",
            "futureEffect",
        ],
        **paired(times),
    )
    return out
