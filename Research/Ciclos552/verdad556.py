"""Este módulo solo se abre tras las predicciones de cada serie. Separa el óptico de lo programado."""

import json

import numpy as np
from malla545 import C25

from campos552 import ROOT, TEST, WORK, bank
from matrices552 import full, times
from nivel552 import IX, T, regional


def anatomical(seed, meta, ab, cut, rows):
    # Control geométrico con pesos fijados antes de estimar T90.
    if seed < 31074001:
        # 24 manos históricas lentas de calibración, sin máscaras. Nunca son de examen.
        assert seed < min(v[0] for v in TEST.values())
        return np.ones((9, 2), bool)
    maskfile = (
        bank(seed).parent if seed >= 31092001 else ROOT / "ciclos540"
    ) / f"masks/{seed}.npz"
    with np.load(maskfile) as f:
        mask, steps = f["masks"], f["steps"]
        assert str(f["sha"]) == rows[1]["sha"]
    if full(seed):
        with np.load(WORK / "camara" / f"{seed}.npz") as f:
            points = f["xy"]
    else:
        from matrices552 import original

        with np.load(original(seed)) as f:
            points = f["xy"][:, IX[:28]]
    ok = []
    for r, p, a in zip(meta, points, ab, strict=True):
        t = T[: len(p)]
        frame = np.rint((t + r["onset"] - times(seed)[0]) * 30).astype(int)
        valid = (
            (t >= 0.6)
            & (frame <= min(round(cut * 30), steps[-1]))
            & (frame >= steps[0])
        )
        indices = np.argmin(abs(frame[:, None] - steps), 1)
        x, y = (
            np.rint((p + 0.5) * mask.shape[2] / 108 - 0.5)
            .astype(int)
            .transpose(2, 0, 1)
        )
        c = mask[
            indices[:, None], y.clip(0, mask.shape[1] - 1), x.clip(0, mask.shape[2] - 1)
        ]
        c[(x < 0) | (x >= mask.shape[2]) | (y < 0) | (y >= mask.shape[1])] = 4

        def support(where):
            if valid.sum() < 5 or not len(where):
                return False
            on = (c[:, 84] <= 1) & ((c[:, where] <= 2).mean(1) >= 0.80)
            return on[valid].mean() >= 0.80

        ok.append([support(C25), support(np.flatnonzero(a[:, 2] > 0))])
    return np.array(ok)


def truth(d, mode):
    fields = []
    for j, s in enumerate(d["hands"][::9]):
        row = slice(9 * j, 9 * j + 9)
        pre, post = times(s)
        cut = post if mode == "corto" else float(mode)
        vals = json.loads((bank(s) / f"meta/{s}.json").read_text())
        assert [(r["case"], r["crf"]) for r in vals] == [
            (c, q) for c in ("llega", "detenida", "nula") for q in (0, 18, 28)
        ]
        mask = anatomical(s, d["m"][row], d["ab"][row], cut, vals)
        for r, k in zip(vals, mask, strict=True):
            assert r["seed"] == s
            level = np.asarray(r["recovery"] or [0.0] * 301)
            tick = min(300, round(cut * 30))
            fields.append(
                dict(
                    seed=s,
                    case=r["case"],
                    y=r["T"] or 0.0,
                    visible=bool(r["T"] and r["T"] <= cut + 1e-6),
                    cut=cut,
                    control=r["case"] != "llega",
                    core=k[0],
                    anatomy=all(k),
                    crf=r["crf"],
                    glove=r["glove"],
                    neighbor=r["neighbor"],
                    light=r["light"],
                    motion=r["motion"],
                    Tlimit=r["limit"] or 0.0,
                    actual=level[tick],
                    late=level[-1],
                    gain=r["contrast"],
                    id=r["key"],
                )
            )
    result = {k: np.array([r[k] for r in fields]) for k in fields[0]}
    assert np.array_equal(result["seed"], d["hands"])
    return result


def optical(z):
    c, w = regional(z)
    # Auditoría a 9–10 s. Una zona ausente sigue sin referencia.
    good = w[:, -6:] > 0
    reliable = good.sum(1) >= 4
    values = (c[:, -6:] * w[:, -6:]).sum(1) / w[:, -6:].sum(1).clip(0.01)
    return values, reliable
