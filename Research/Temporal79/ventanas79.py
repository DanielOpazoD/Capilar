"""Diagnóstico de las cabezas antes de la política. Nunca autoriza una emisión."""

import torch
import numpy as np
from datos79 import EXAM, aligned, ref, load, device, HOME, HERE
from examen79 import save, verify
from rasgos77 import describe


@torch.inference_mode()
def predict_heads(models, x, h):
    device = next(models[0].parameters()).device
    predictions = []
    idx = round((h - 0.5) * 4)
    for i in range(0, len(x), 128):
        u = torch.as_tensor(x[i : i + 128], device=device, dtype=torch.float32)
        results = []
        for m in models:
            lp, res, passed, local, rem = m(u, torch.full((len(u),), h, device=device))
            results.append(torch.cat([lp.exp(), 2 * rem[:, idx : idx + 1]], 1))
        predictions.append(torch.stack(results, 1).cpu().numpy())
    return np.concatenate(predictions)


def select(prob, observed, label, ids):
    s = np.arange(len(ids))
    v = prob[ids, s]
    target = observed[ids, s]
    return dict(
        n=len(v),
        nTrue=int(target.sum()),
        brier=float(np.mean((v - target) ** 2)),
        hit90=int(((v >= 0.9) & target).sum()),
        false90=int(((v >= 0.9) & ~target).sum()),
        counts=np.bincount(ids, minlength=4).tolist(),
    )


def windows():
    models = load(device())
    out = {}
    horizons = [3.0, 5.0, 7.0, 9.75]
    m = ref.entrada(EXAM)
    x = m["x"]
    r = aligned(EXAM, m)
    t = np.array(
        [a["T"] + a["start"] - a["q"]["start"] if a["T"] else np.inf for a in r]
    )
    is_slow = np.array([(a["T"] or 0) >= 6 for a in r])
    probs = []
    observed = []
    caps = []
    g = x[..., 1].astype("f") - x[..., 7].astype("f")
    u = np.median(g, axis=2)
    for h in horizons:
        z = predict_heads(models, x, h)
        assert np.isfinite(z).all()
        yes = t <= h
        probs.append(1 - z[:, :, 38].mean(1))
        observed.append(yes)
        k = round((h - 0.5) * 4)
        caps.append(
            (u[:, k - 2 : k + 1].mean(1) < 0.16 * u[:, :4].mean(1))
            & (u[:, :4].mean(1) > 0)
        )
        block = {}
        for name, zz in [
            ("todas", z),
            ("general", z[:, ::3]),
            ("lento", z[:, 1::3]),
            ("censura", z[:, 2::3]),
        ]:
            a = zz.mean(1)
            mass = 1 - a[:, 38]
            remaining = a[:, 39]
            # Only compare against future T90 when the crossing truly occurs within the movie.
            eligible = is_slow & (t > h) & (t <= h + 4)
            d = abs(remaining[eligible] - (t[eligible] - h))
            block[name] = dict(
                brier=float(((mass - yes) ** 2).mean()),
                confirmed=int(((mass >= 0.9) & yes).sum()),
                false90=int(((mass >= 0.9) & ~yes).sum()),
                pending=int(eligible.sum()),
                remainingMAE=float(d.mean()) if len(d) else None,
                remainingHit=int((d < 0.5).sum()),
                remainingMedian=float(np.median(t[eligible] - h)) if len(d) else None,
                fixed2MAE=float(abs(t[eligible] - h - 2).mean()) if len(d) else None,
            )
        print(h, block["todas"], flush=True)
        out[str(h)] = block
    ids = np.stack(caps).copy()
    ids[-1] = True
    ix = ids.argmax(0)
    out["corte"] = {
        key: select(np.stack(probs), np.stack(observed), key, a)
        for key, a in [
            ("color", ix),
            ("permutado", np.random.default_rng(79202).permutation(ix)),
        ]
    }
    save("Ventanas.json", out)


def camera():
    from datos79 import records
    from experto79 import vote, status
    from perfiles79 import features
    import json

    f = HOME / "camara"
    with np.load(f / "perfiles79.npz") as z, np.load(f / "q79.npz") as q:
        assert np.array_equal(z["key"], q["key"]) and np.array_equal(
            z["arms"], q["arms"]
        )
        good = z["available"].all(1)
        assert good.sum() == 60 and np.array_equal(good, z["available"].any(1))
        x = z["x"][good].reshape(-1, 38, 13, 24)
        profiles = [
            dict(zip(q["fields"], row, strict=True))
            for row in q["q"][good].reshape(-1, 13)
        ]
        ids = list(z["key"][good])
        arms = list(z["arms"])
    source = {r["key"]: r for r in records("ciega77")}
    y = np.array([source[k]["T"] or -1 for k in ids])
    ok = y > 0
    z = predict_heads(load(device()), x, 9.75)[:, :, :39]
    proposed = vote(features(x, z), z)
    cutoff = json.loads((HERE / "Politica.json").read_text())["cut"]
    allow = np.array(
        [
            status(a, b) == "elegible" and b[1] > cutoff
            for a, b in zip(profiles, proposed, strict=True)
        ]
    ).reshape(-1, 4)
    out = {}
    for j, name in enumerate(arms):
        g = {}
        for k, yhat in [
            ("tiempo", z[:, :9]),
            ("zonas", z[:, 9:18]),
            ("camara", z[:, 18:]),
            ("todas", z),
        ]:
            a = describe(yhat.mean(1)).reshape(-1, 4, 9)
            err = abs(y[ok] - a[ok, j, 2])
            g[k] = dict(
                n=int(ok.sum()),
                meanError=float(err.mean()),
                hit=int((err < 0.5).sum()),
                moved=int((abs(a[ok, j, 2] - a[ok, 0, 2]) >= 0.5).sum()),
                brier=float(((a[:, j, 0] - ok) ** 2).mean()),
                false90=int((a[~ok, j, 0] >= 0.9).sum()),
            )
        g["eligibleCross"] = int(allow[ok, j].sum())
        g["eligibleFalse"] = int(allow[~ok, j].sum())
        out[str(name)] = g
    save("ContrasteCamara.json", out)


if __name__ == "__main__":
    import sys

    verify()
    torch.set_num_threads(2)
    {"camara": camera, "ventanas": windows}[sys.argv[1]]()
