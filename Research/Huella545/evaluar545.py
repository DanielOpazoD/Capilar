"""Informe pareado. Toda la decisión queda definida antes de leer las referencias nuevas."""

import csv, json, sys
from pathlib import Path
import numpy as np
from extraer545 import WORK, HERE, SEEDS
from gradiente545 import NAMES, experiment
from relojes545 import Signals, COLUMN, predict
from huella545 import FIXED


def outcomes(t, reported, anatomy):
    n = np.isfinite(reported)
    e = np.abs(reported - t.y)
    valid = n & t.hit
    correct = valid & anatomy & (e < 0.5)
    false = n & ~t.hit
    out = dict(
        reported=int(n.sum()),
        visibleReported=int(valid.sum()),
        wrongTissue=int((n & ~anatomy).sum()),
        fp=int((n & (t.y == 0)).sum()),
        early=int((n & (t.y > t.post)).sum()),
        correct=int(correct.sum()),
        hands=int(correct.reshape(-1, 9).any(1).sum()),
        mae=float(e[valid].mean()) if valid.any() else None,
    )
    return out, false


def interval(d, rows, draw):
    # Una fila por toma o por pareja completa–detenida, en bloques de mano.
    d = np.asarray(d)
    num = np.where(rows, d, 0).reshape(96, -1).sum(1)
    den = rows.reshape(96, -1).sum(1)
    sim = num[draw].sum(1) / np.maximum(1, den[draw].sum(1))
    return dict(
        mean=float(num.sum() / max(den.sum(), 1)),
        ci95=np.percentile(sim, [2.5, 97.5]).tolist(),
    )


def compute(folder, models):
    test = Signals(folder / "test.npz")
    assert test.ids == set(SEEDS["test"])
    assert not test.ids.intersection(
        s for k in ("fit", "cal", "spatial") for s in SEEDS[k]
    )
    assert len(test.m) == 864
    use = test.hit & test.good
    idx = np.flatnonzero(use)
    idx = idx[test.good[idx + 3]]
    draw = np.random.default_rng(545).integers(0, 96, (5000, 96))
    area = {
        k: dict(
            zip(("foot", "core", "purity", "outside", "pixels"), a.mean(0).tolist())
        )
        for k, a in test.area.items()
    }
    stats = dict(
        total=len(use),
        full=int((test.y > 0).sum()),
        visible=int(test.hit.sum()),
        common=int(use.sum()),
        paired=len(idx),
        controls=int((test.y == 0).sum()),
        early=int((test.y > test.post).sum()),
        hands=len(set(test.m[i]["seed"] for i in idx)),
        area=area,
        lab={},
        frozen={},
        gradients=experiment(),
    )
    old = np.load(folder / "original.npy")
    new = np.load(folder / "amplia.npy")
    oldres, oldfp = outcomes(test, old, test.anatomy[:, 0])
    newres, newfp = outcomes(test, new, test.anatomy[:, 1])
    newres["addedFalse"] = int((newfp & ~oldfp).sum())
    stats["frozen"] = {"C25": oldres, "A25": newres}
    pred = {}
    ed = {}
    win = {}
    rows = []
    for name in NAMES:
        model, cut = models[name]
        s, t, gate = predict(model, test, name)
        ok = test.anatomy[:, COLUMN[name]]
        y = np.where((s > cut) & gate, t, np.nan)
        res, false = outcomes(test, y, ok)
        pred[name] = (s, t, y)
        err = abs(t - test.y)
        ed[name] = err
        # Comparación con parada emparejada sobre el mismo dedo e idéntica codificación.
        w = (s[idx] > s[idx + 3]).astype(float) + 0.5 * (s[idx] == s[idx + 3])
        win[name] = w
        pairmask = np.zeros(len(test.m), bool)
        pairmask[idx] = True
        v = np.zeros(len(test.m))
        v[idx] = w
        data = dict(
            accepted=res,
            addedFalse=int((false & ~oldfp).sum()),
            cut=cut,
            tracking=int(ok.sum()),
            usable=int(test.valid[:, NAMES.index(name)].sum()),
            forcedMAE=float(err[use].mean()),
            forcedHalf=int((err[use] < 0.50).sum()),
            pair=interval(v, pairmask, draw),
            diffMAE=interval(err - ed.get("C25", err), use, draw)
            if name != "centro"
            else None,
        )
        if name not in ("gradiente", "permutada"):
            col = [*FIXED, "huella"].index(name)
            delta = test.delta[:, col]
            c = delta[idx] - delta[idx + 6]
            data["contrast"] = float(np.nanmedian(c))
        if name == "gradiente":
            data["gradientMAE"] = interval(err - ed["huella"], use, draw)
        stats["lab"][name] = data
    for a, b in [
        ("gradiente", "huella"),
        ("gradiente", "permutada"),
        ("C81", "C25"),
        ("A25", "C25"),
        ("A169", "C81"),
        ("huella", "C25"),
    ]:
        v = np.zeros(len(test.m))
        v[idx] = win[a] - win[b]
        stats["lab"][a].setdefault("diffPair", {})[b] = interval(v, pairmask, draw)
    for i, m in enumerate(test.m):
        rows.append(
            [
                m["seed"],
                m["case"],
                m["crf"],
                round(m["post"], 4),
                m["T"],
                int(use[i]),
                old[i],
                new[i],
                *[q[i] for name in NAMES for q in pred[name]],
            ]
        )
    header = "mano caso crf segundos T90 comun original544 ampliado544".split() + [
        f"{k}_{j}" for k in NAMES for j in ["puntaje", "forzado", "emitido"]
    ]
    return stats, header, rows


def run(folder, models, out):
    stats, header, rows = compute(folder, models)
    (out / "Resultados545.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    with (out / "Mediciones545.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for row in rows:
            w.writerow(
                [
                    ("" if not np.isfinite(a) else round(float(a), 6))
                    if isinstance(a, (float, np.floating))
                    else a
                    for a in row
                ]
            )
    print("OK", len(rows))


if __name__ == "__main__":
    if sys.argv[1:] == ["local"]:
        import joblib

        run(WORK, joblib.load(WORK / "models.local"), HERE)
    else:
        from relojes545 import train

        path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "matrices"
        run(path, train(path), HERE)
