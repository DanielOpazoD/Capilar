"""Examen por mano. Las tres versiones de un clip no son sujetos independientes."""

import csv, json
from collections import Counter
import numpy as np
from rutas544 import HERE
from analisis544 import measure, WINDOWS, anatomy, objective
from decision544 import choose
from decision538 import decide
from metricas538 import counts
from lector544 import cuts
from controles544 import illumination, drift


def paired(a, b):
    x = (b.astype(int) - a.astype(int)).reshape(-1, 9).sum(1)
    sims = np.random.default_rng(544).choice(x, (10000, len(x))).sum(1)
    return dict(
        delta=int(x.sum()),
        ci=np.percentile(sims, [2.5, 97.5]).tolist(),
        won=int((x > 0).sum()),
        lost=int((x < 0).sum()),
    )


def compare(m, k, p, ok):
    y, visible = objective(m, k)
    active = np.isfinite(p)
    right = (np.abs(p - y) < 0.5) & visible & active & ok
    card = counts(m, k, p)
    card.update(
        target=int(ok.sum()),
        wrong=int((active & ~ok).sum()),
        joint=int(right.sum()),
        jointHands=len({r["seed"] for r, c in zip(m, right) if c}),
        null=int(sum(v and r["case"] == "nula" for v, r in zip(active, m))),
        stopped=int(
            sum(v and r["case"] != "nula" and not r["T"] for v, r in zip(active, m))
        ),
    )
    return card, right


def public(m):
    return [
        {
            k: r[k]
            for k in ("pre", "post", "quality", "onset", "confidence", "second", "veto")
        }
        for r in m
    ]


def run():
    from sellar544 import verify

    verify()
    with np.load(HERE / "Examen544.npz") as z:
        x = z["x"]
        m = json.loads(str(z["meta"]))
        g = z["audit"]
        old = json.loads(str(z["prev"]))
        prior = z["prior"]
        geo = z["geo"]
        t = z["t"]
    assert len(x) == 864 and len({r["seed"] for r in m}) == 96
    assert all(len({r["seed"] for r in m[i : i + 9]}) == 1 for i in range(0, len(m), 9))
    data = measure(x, public(m))
    idx = np.arange(4, len(m), 9)
    ctrl = measure(illumination(x[idx]), public([m[i] for i in idx]))
    assert all(m[i]["T"] is None and m[i]["case"] != "nula" for i in idx)
    glare = measure(drift(x[idx]), public([m[i] for i in idx]))
    limits = cuts()
    results = {}
    detail = []
    for j, k in enumerate(WINDOWS):
        ok = anatomy(m, g, x[:, :, 140], k)
        base = anatomy(old, geo, t, k)
        a = data[j]
        numbers, why = zip(*(choose(v, limits) for v in a))
        p = np.array(numbers)
        orig = prior[j]
        before, r0 = compare(m, k, orig, base)
        after, r1 = compare(m, k, p, ok)
        y, visible = objective(m, k)
        arms = [decide(v[:118], limits) for v in a]
        ablation = {
            key: counts(m, k, [r[key] for r in arms])
            for key in (
                "local",
                "relativa",
                "localAux",
                "relativaAux",
                "red",
                "exponencial",
            )
        }
        report = dict(
            old=before,
            new=after,
            paired=paired(r0, r1),
            identity=paired(base, ok),
            reasons=dict(Counter(why)),
            newFP=int((np.isfinite(p) & ~np.isfinite(orig) & ~visible).sum()),
            localLight=int(sum(np.isfinite(choose(v, limits)[0]) for v in glare[j])),
            exposure=int(sum(np.isfinite(choose(v, limits)[0]) for v in ctrl[j])),
            byArm=ablation,
            subsets={},
        )
        for name, mask in (
            [
                ("guante", [r["glove"] for r in m]),
                ("sin_guante", [not r["glove"] for r in m]),
                ("vecino", [bool(r["neighbor"]) for r in m]),
                ("unico", [r["fingers"] == 1 for r in m]),
                ("varios", [r["fingers"] > 1 for r in m]),
            ]
            + [(str(c), [r["crf"] == c for r in m]) for c in (0, 18, 28)]
            + [
                ("bloque" + str(l), [r["seed"] // 1000 == 31087 + l for r in m])
                for l in range(3)
            ]
        ):
            take = np.array(mask, bool)
            sub = [r for r, b in zip(m, take) if b]
            report["subsets"][name] = dict(
                old=compare(sub, k, orig[take], base[take])[0],
                new=compare(sub, k, p[take], ok[take])[0],
            )
        results[str(k)] = report
        print(k, before, after, report["exposure"], report["newFP"], flush=True)
        for i, r in enumerate(m):
            detail.append(
                [
                    k,
                    r["seed"],
                    r["case"],
                    r["crf"],
                    r["post"] if k == "corto" else k,
                    r["T"],
                    int(visible[i]),
                    int(base[i]),
                    int(ok[i]),
                    round(orig[i], 5) if np.isfinite(orig[i]) else "",
                    round(p[i], 5) if np.isfinite(p[i]) else "",
                    why[i],
                    int(r0[i]),
                    int(r1[i]),
                ]
            )
    with (HERE / "Comparacion544.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "corte mano caso crf segundos T90 visible tejido538R tejido544 tiempo538R tiempo544 razon acierto538R acierto544".split()
        )
        w.writerows(detail)
    (HERE / "Resultados544.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
