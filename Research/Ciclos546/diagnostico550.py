"""Medidas descriptivas. Nunca forman parte de las entradas ni de la decisión."""

from contacto546 import HERE, Z, data, targets, GROUPS
from canales547 import STEPS, relative
from malla545 import UV
from ondas549 import pattern
from huella545 import classes, locations, anchor_mask
import numpy as np
import json


def timing(signal, w):
    # Centro temporal del cambio. El extremo del clip solo se permite en este diagnóstico.
    total = signal[-3:].mean(0) - signal[:3].mean(0)
    n = len(signal)
    p = ((signal - signal[:3].mean(0)) / np.maximum(total, 0.012)).clip(0, 1)
    tau = (1 - p).sum(0) / 15
    w = w * (total > 0.012)
    x, y = UV.T
    rho = np.hypot(x, y)

    def avg(mask):
        v = w * mask
        return np.sum(v * tau) / v.sum() if v.sum() > 1.5 and n >= 12 else np.nan

    return np.array([avg(rho > 0.56) - avg(rho < 0.4), avg(x > 0.25) - avg(x < -0.25)])


def measure(s, group, fixed):
    x, raw, d, m = data(s)
    with np.load(Z / group / f"masks/{s}.npz") as a:
        pair = (a["masks"], a["steps"])
    oc, ref, aligned = targets(s, raw, m)
    weights = fixed[:, :, 2]
    oc_pred = fixed[:, :, 0] > 0.5
    _, qual, _ = relative(x, raw)
    rows = []
    for i, r in enumerate(m):
        ground = classes(anchor_mask(pair, r), locations(r)) <= 1
        focus = weights[i] > 0
        idx = x[i, STEPS, 140] >= 0.599
        bgr = qual[i, idx].min(0) > 0.35 if idx.any() else np.zeros((169, 3), bool)
        matched = aligned[i] and i < 3

        def ratio(a, b):
            return float(a.sum() / max(1, b.sum()))

        row = dict(
            glove=r["glove"],
            case=r["case"],
            matched=bool(matched),
            occIoU=ratio(oc_pred[i] & oc[i], oc_pred[i] | oc[i]),
            occFraction=ratio(oc[i], np.ones(169)),
            occAsFoot=ratio(oc[i] & ground, oc[i] | ground),
            footIoU=ratio(focus & ground, focus | ground),
            inFoot=ratio(focus & ground, focus),
            n=int(focus.sum()),
            bg=int((focus & bgr[:, :2].all(1)).sum()),
            rgb=int((focus & bgr.all(1)).sum()),
            bleach=float(np.mean(fixed[i, :, 1][focus])) if focus.any() else None,
        )
        if matched:
            delta = abs(ref[i] - fixed[i, :, 1])
            row.update(
                bleachMAE=float(delta.mean()),
                constantMAE=float(abs(ref[i] - 0.296385).mean()),
                matchedDelta=float((fixed[i, :, 1] - fixed[i + 6, :, 1]).mean()),
            )
        rows.append(row)
    return rows


def paired(s, group, fixed):
    # Orientación y magnitud entre pares en las posiciones de la primera toma.
    x, raw, d, m = data(s)
    r = m[1]
    if group != "ondas":
        return None
    bank = Z / group / "banco"
    meta = json.loads((bank / f"meta/{s}.json").read_text())
    with np.load(bank / f"zonas/{s}.npz") as f:
        for j, k in enumerate(["llega", "detenida"]):
            y = f[k] @ f["weights"]
            np.testing.assert_allclose(y, meta[3 * j]["recovery"], rtol=0, atol=1.1e-9)
        upper = float(meta[0]["recovery"][-1])
        lower = float(meta[3]["recovery"][-1])
        assert upper in [0.905, 0.91] and lower in [0.89, 0.895]
    pr = pattern(s)
    idx = 0 if pr in ("centro", "borde") else 1
    sign = 1 if pr in ("centro", "izquierda") else -1
    answer = dict(
        hand=s, kind=pr, upper=upper, lower=lower, visible=bool(r["T"] <= r["post"])
    )
    # Un códec por mano, sin optimizar el elegido según el acierto.
    i = 1
    t = x[i, :, 140]
    good = np.flatnonzero((t >= 0.599) & (t <= 2.4))
    if len(good) < 12 or abs(r["pre"] - r["onset"]) > 0.25:
        return answer
    c = raw[i, good, :, :3].clip(8)
    f = np.log(c[:, :, 2] / c[:, :, 1])
    shaft = x[i, good, 75:99].reshape(len(good), 8, 3).clip(8)
    f -= np.median(np.log(shaft[:, :, 2] / shaft[:, :, 1]), 1)[:, None]
    ww = fixed[i, :, 2] * (raw[i, good, :, 3].min(0) > 0.35)

    def lag(order):
        # Se muestrea a la misma frecuencia efectiva de la red.
        return float(timing(f[::2, order], ww[order])[idx] * sign)

    rng = np.random.default_rng([s, 550])
    real = lag(np.arange(169))
    blind = np.array([lag(rng.permutation(169)) for _ in range(100)])
    if np.isfinite(real) and np.isfinite(blind).any():
        answer.update(
            lag=real, permutedHit=float(np.mean(blind[np.isfinite(blind)] > 0))
        )
    return answer


def run(group):
    with np.load(Z / (group + ".npz")) as a:
        local = a["local"]
    rows = []
    paired_rows = []
    for i, s in enumerate(GROUPS[group]):
        pred = local[i * 9 : i * 9 + 9]
        rows += measure(s, group, pred)
        if group == "ondas":
            paired_rows.append(paired(s, group, pred))
    out = {
        k: float(np.mean([r[k] for r in rows if r.get(k) is not None]))
        for k in [
            "occIoU",
            "occFraction",
            "occAsFoot",
            "footIoU",
            "inFoot",
            "n",
            "bg",
            "rgb",
            "bleachMAE",
            "constantMAE",
            "matchedDelta",
        ]
    }
    out.update(matches=sum(r["matched"] for r in rows))
    for k in ["llega", "detenida", "nula"]:
        out[k] = float(
            np.mean(
                [
                    r["bleach"]
                    for r in rows
                    if r["case"] == k and r["bleach"] is not None
                ]
            )
        )
    if paired_rows:
        vals = [v for v in paired_rows if "lag" in v]
        out.update(
            nDir=len(vals),
            dirHits=sum(v["lag"] > 0 for v in vals),
            dirMixed=float(np.mean([v["permutedHit"] for v in vals])),
            paired=paired_rows,
        )
    (HERE / f"Diagnostico-{group}.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    import sys

    for g in sys.argv[1:]:
        run(g)
