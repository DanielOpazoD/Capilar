"""Contraste pareado. El sello de la política se comprueba antes de cargar las etiquetas."""

import numpy as np
import json, csv
from hashlib import sha256
from contacto546 import GROUPS, HERE, Z
from decision550 import inputs, decide
from relojes545 import Signals
from evaluar545 import outcomes
from ondas549 import pattern

PANELS = ("examen", "replica", "ondas")
ARMS = ["promedio", "mezcla", "mapa", "dinamica"]


def seal():
    names = [
        "contacto546.py",
        "canales547.py",
        "train550.py",
        "ondas549.py",
        "banco550.py",
        "matrices550.py",
        "comparador550.py",
        "inferir550.py",
        "decision550.py",
        "evaluar550.py",
        "Ajuste550.json",
        "lector550.py",
        "portar550.py",
        "Mascaras546.npz",
        "nube/matrices.json",
        "nube/entrenar550.py",
        "nube/Nube.json",
        "Plan.md",
    ]
    files = [HERE / k for k in names] + list((HERE / "nube/pesos").glob("color*"))
    assert len(files) == len(names) + 32
    return {
        str(p.relative_to(HERE)): sha256(p.read_bytes()).hexdigest()
        for p in sorted(files)
    }


def mean(a):
    return float(np.mean(a)) if len(a) else None


def precision(a, y):
    return mean(abs(a - y))


def draw_delta(diff, valid, draw):
    h = draw.shape[1]
    num = np.where(valid, diff, 0).reshape(h, -1).sum(1)
    den = valid.reshape(h, -1).sum(1)
    ci = np.percentile(num[draw].sum(1) / den[draw].sum(1).clip(1), [2.5, 97.5])
    return dict(delta=float(num.sum() / max(1, den.sum())), ci95=ci.tolist())


def diagnostic(d, a):
    common = d.hit & d.anatomy[:, 4] & a["ok"]
    paired = np.flatnonzero(common)
    paired = paired[d.anatomy[paired + 3, 4] & a["ok"][paired + 3]]
    H = len(d.ids)
    draw = np.random.default_rng(557).integers(0, H, (10000, H))
    err = abs(a["clock"] - d.y[:, None])
    win = a["hit"][paired] - a["hit"][paired + 3]
    rank = 0.5 + 0.5 * np.sign(win)
    out = dict(
        n=int(common.sum()),
        pairs=len(paired),
        hands=len(set(d.m[i]["seed"] for i in paired)),
    )
    for j, k in enumerate(ARMS):
        out[k] = dict(
            mae=mean(err[common, j]),
            ranking=mean(rank[:, j]),
            within=mean(err[common, j] < 0.5),
            bias=mean(a["clock"][common, j] - d.y[common]),
        )
    out["differenceError"] = draw_delta(err[:, 3] - err[:, 1], common, draw)
    full = np.zeros(len(d.m))
    used = np.zeros(len(d.m), bool)
    full[paired] = rank[:, 3] - rank[:, 1]
    used[paired] = True
    out["differenceRank"] = draw_delta(full, used, draw)
    return out


def replay(group):
    from types import SimpleNamespace

    with np.load(HERE / f"Repetir-{group}.npz", allow_pickle=False) as f:
        m = json.loads(str(f["meta"]))
        y = np.asarray([r["T"] or 0 for r in m])
        post = np.asarray([r["post"] for r in m])
        d = SimpleNamespace(
            m=m,
            y=y,
            post=post,
            hit=(y > 0) & (y <= post),
            anatomy=f["anatomy"],
            ids=set(r["seed"] for r in m),
        )
        a = {k[3:]: f[k] for k in f if k.startswith("ev_")}
        return d, a, f["base"], f["projected"]


def block(group, cut, offline):
    if offline:
        d, a, base, projected = replay(group)
    else:
        root = Z / group
        d = Signals(root / "test.npz")
        a = inputs(group, d.m)
        base = np.load(root / "original.npy")
        projected = np.load(root / "huella.npy")
        np.savez_compressed(
            HERE / f"Repetir-{group}.npz",
            meta=json.dumps(d.m),
            anatomy=d.anatomy,
            base=base,
            projected=projected,
            **{"ev_" + k: v for k, v in a.items()},
        )
    assert [r["seed"] for r in d.m[::9]] == GROUPS[group]
    np.testing.assert_equal(base, a["old"])
    pred = {"544": base, "545": projected, "550": decide(a, cut)}
    reported = np.isfinite(base)
    np.testing.assert_equal(pred["550"][reported], base[reported])
    oldok = d.anatomy[:, 0]
    identity = {
        "544": oldok,
        "545": d.anatomy[:, 4],
        "550": np.where(reported, oldok, oldok & d.anatomy[:, 4]),
    }
    h = len(d.ids)
    neighbors = np.array([r["neighbor"] for r in d.m])
    null = np.array([r["case"] == "nula" for r in d.m])
    glove = np.array([r["glove"] for r in d.m])
    hasOther = np.array([r["fingers"] > 1 for r in d.m])
    badWindow = np.array([abs(r["pre"] - r["onset"]) > 0.25 for r in d.m])
    out = dict(
        n=len(d.m),
        hands=h,
        visible=int(d.hit.sum()),
        control=int((d.y == 0).sum()),
        stopped=int(((d.y == 0) & ~null).sum()),
        null=int(null.sum()),
        neighborNull=int((null & neighbors).sum()),
        censored=int((d.y > d.post).sum()),
        onsetOff=int(badWindow.sum()),
        diagnostics=diagnostic(d, a),
        results={},
    )
    draw = np.random.default_rng(550).integers(0, h, (10000, h))
    old = (abs(base - d.y) < 0.5) & d.hit & oldok
    err = reported & (~d.hit | ~oldok)
    for key, y in pred.items():
        ok = identity[key]
        e = abs(y - d.y)
        number = np.isfinite(y)
        valid = number & d.hit
        correct = (e < 0.5) & d.hit & ok
        res, _ = outcomes(d, y, ok)
        delta = (correct.astype(int) - old).reshape(h, 9).sum(1)
        ci = np.percentile(delta[draw].sum(1), [2.5, 97.5])
        res.update(
            coverage=res["correct"] / out["visible"],
            pointCoverage=res["visibleReported"] / out["visible"],
            gained=int((correct & ~old).sum()),
            lost=int((old & ~correct).sum()),
            newErrors=int((number & (~d.hit | ~ok) & ~err).sum()),
            newFP=int((number & ~reported & (d.y == 0)).sum()),
            falseHands=int((number & (d.y == 0)).reshape(-1, 9).any(1).sum()),
            wrongTime=int((valid & (e >= 0.5)).sum()),
            neighborNullFP=int((number & null & neighbors).sum()),
            stoppedFP=int((number & (d.y == 0) & ~null).sum()),
            nullFP=int((number & null).sum()),
            added=int((number & ~reported).sum()),
            addedMAE=mean(e[valid & ~reported]),
            handsWon=int((delta > 0).sum()),
            handsLost=int((delta < 0).sum()),
            ci95=ci.tolist(),
            sharedMAE=mean(e[valid & reported]),
            bias=mean((y - d.y)[valid]),
            errorMax=float(e[valid].max()) if valid.any() else None,
        )
        res["subgroups"] = {}
        for k, u in [
            ("glove", glove),
            ("bare", ~glove),
            ("several", hasOther),
            ("neighbor", neighbors),
            ("fast", d.y < 1.2),
            ("middle", (d.y >= 1.2) & (d.y < 1.7)),
            ("late", d.y >= 1.7),
        ]:
            res["subgroups"][k] = [int((correct & u).sum()), int((d.hit & u).sum())]
        out["results"][key] = res
    rows = []
    for i, r in enumerate(d.m):
        row = dict(
            panel=group,
            mano=r["seed"],
            caso=r["case"],
            crf=r["crf"],
            guante=r["glove"],
            vecino=r["neighbor"],
            dedos=r["fingers"],
            patron=pattern(r["seed"]) if group == "ondas" else r["family"],
            control=r["limit"],
            fin=r["post"],
            T90=r["T"],
            visible=bool(d.hit[i]),
            identidad25=bool(oldok[i]),
            identidad169=bool(d.anatomy[i, 4]),
            elegible=bool(a["eligible"][i]),
            evidencia=float(a["score"][i]),
            corte=cut,
        )
        for key, value in pred.items():
            row["T" + key] = float(value[i]) if np.isfinite(value[i]) else None
        for j, k in enumerate(ARMS):
            row["reloj_" + k] = float(a["clock"][i, j])
            row["score_" + k] = float(a["hit"][i, j])
        rows.append(row)
    return out, rows


def run(offline):
    assert seal() == json.loads((HERE / "Sello550.json").read_text())
    cut = json.loads((HERE / "Ajuste550.json").read_text())["cut"]
    out = {}
    rows = []
    for g in PANELS:
        stats, table = block(g, cut, offline)
        out[g] = stats
        rows += table
        for key, v in stats["results"].items():
            print(
                g,
                key,
                v["correct"],
                stats["visible"],
                v["mae"],
                v["fp"],
                v["early"],
                v["wrongTissue"],
            )
    (HERE / "Resultados550.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    with (HERE / "Tomas550.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["freeze"]:
        with (HERE / "Sello550.json").open("x") as f:
            json.dump(seal(), f, indent=2)
    else:
        run(sys.argv[1:] == ["replay"])
