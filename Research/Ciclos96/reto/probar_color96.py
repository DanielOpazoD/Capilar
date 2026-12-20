"""Control por integración directa sobre los píxeles del tejido. Solo desarrollo."""

import json

import numpy as np
from atlas80 import GRID as POINTS

from luz96 import GRID, OUT, plan, scene, src


def check(bank, arm, seed):
    states, rows = scene(bank, arm, seed)
    target, hand = states[0][:2]
    ids, (a, b, c), _ = hand.layers[hand.target]
    v, u = np.divmod(ids, target["width"])
    uv = hand.p65["uv"][v, u].astype(float)
    rest = hand.rest.reshape(-1, 3)[ids] - hand.fixedSpec.ravel()[ids, None]
    peak = 0.0
    shift = 0.0
    count = 0
    with np.load(OUT / f"{bank}.npz", allow_pickle=False) as labels:
        rgb = labels["rgbCanonical"]
        basal = labels["rest"]
        index = {k: i for i, k in enumerate(labels["keys"].tolist())}
        for (r, h, _, _), row in zip(states, rows, strict=True):
            ix = index[row["key"]]
            clock = np.arange(-round(30 * r["start"]), 301) / 30
            y, group, weights, _, _ = src.sim.fields(h, r, clock)
            # Proyectar la rejilla original de atlas80 sobre las coordenadas UV.
            mu = weights @ uv
            uvz = (uv - mu) / np.sqrt(weights @ ((uv - mu) ** 2))
            m = weights[None] * np.exp(
                -np.sum((uvz[None] - POINTS[:13, None].astype(float)) ** 2, axis=2)
                / 0.30
            )
            m /= m.sum(axis=1, keepdims=True)
            expected, _ = src.sim.material(h, r)
            shift = max(
                shift, float(np.abs(m @ np.stack((u, v), axis=1) - expected).max())
            )
            # Aplicar el polinomio completo por píxel antes de integrar la zona.
            for j in [-1, 0, 1, 4, 11, 20, 25, 33, 37]:
                if j == -1:
                    residual = np.zeros(len(group))
                    reference = basal[ix]
                else:
                    residual = np.asarray(
                        [np.interp(GRID[j], clock, yi) for yi in y.T]
                    )[group]
                    reference = rgb[ix, j]
                delta = r["amp"] * residual[:, None]
                pix = rest + r["tissue81"] * delta * (a + delta * (b + delta * c))
                color = 255 * np.clip((m @ pix) * r["atten69"], 0, 1) ** (1 / 2.2)
                peak = max(peak, float(np.max(np.abs(color - reference))))
                count += color.size
    assert shift < 0.001 and peak < 0.001, (shift, peak)
    return dict(
        bank=bank, arm=arm, seed=seed, channels=count, maxRGB=peak, maxPositionPx=shift
    )


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    src.sim.pool_init()
    reports = []
    for bank in ("84", "simetrico"):
        _, groups = plan(bank)
        for arm, ids in groups.items():
            for s in (ids[0], ids[-1]):
                reports.append(check(bank, arm, s))
    print(json.dumps(reports, indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
