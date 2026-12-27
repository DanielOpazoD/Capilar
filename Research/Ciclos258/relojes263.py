"""Contraste de desplazamiento sobre las mismas manos. Los relojes internos no son resultados emitidos."""

from collections import defaultdict
from comparar263 import groups
from metricas263 import ROOT, read, compare, summary
import numpy as np
import json, csv


def bands(values):
    return [float(q) for q in np.quantile(values, [0.025, 0.975])]


def study(rows):
    index = defaultdict(dict)
    for r in rows:
        if r["bank"] != "estres":
            continue
        k = r["slot"]
        assert (r["T"] is None) == bool(k & 1)
        index[r["seed"]][k] = r
    assert all(len(v) == 8 for v in index.values())
    hands = {
        k: v for k, v in index.items() if all("scores" in v[i] for i in range(0, 8, 2))
    }
    assert all(len({v[i]["T"] for i in range(0, 8, 2)}) == 1 for v in hands.values())

    def mat(f):
        return np.array([[f(h[k]) for k in range(0, 8, 2)] for h in hands.values()])

    y = mat(lambda r: r["T"])
    base = mat(lambda r: r["scores"][10])
    pair = mat(lambda r: r["scores"][11])
    p = mat(lambda r: r["scores"][1])
    q = mat(lambda r: r["scores"][12])
    w = np.random.default_rng(263).dirichlet(np.ones(len(hands)), 20000)

    def effect(x):
        change = x[:, 2:] - x[:, :2]
        d = change.mean(1)
        absolute = abs(change).mean(1)
        return dict(
            byArm=x.mean(0).tolist(),
            delta=float(d.mean()),
            interval=bands(w @ d),
            abs=float(absolute.mean()),
            absInterval=bands(w @ absolute),
        )

    def error(v):
        d = abs(v - y)
        return dict(
            timing=effect(v - y),
            mae=effect(d),
            hit=effect((d < 0.5).astype(float)),
            totalError=float(d.mean()),
            nHit=int((d < 0.5).sum()),
            large=int((d >= 1).sum()),
        )

    arms = {
        str(k): {
            v: summary([r for h in index.values() for r in (h[k], h[k + 1])], v)
            for v in ("244", "256", "262")
        }
        for k in range(0, 8, 2)
    }
    distance = lambda x: abs(x[:, 2:] - x[:, :2]).mean(1)
    change = distance(pair) - distance(base)
    mae = (abs(pair - y) - abs(base - y)).mean(1)
    observed = [
        r
        for r in rows
        if r["bank"] == "estres" and r["244"] and not compare(r, "244")[1]
    ]

    def err(k):
        return (
            sum(abs(r["scores"][k] - r["T"]) for r in observed) / len(observed)
            if observed
            else None
        )

    return dict(
        totalHands=len(index),
        hands=len(hands),
        n=4 * len(hands),
        base=error(base),
        paired=error(pair),
        p258=effect(p),
        p261=effect(q),
        observed=dict(n=len(observed), base=err(10), pair=err(11)),
        arms=arms,
        motionDiff=float(change.mean()),
        motionInterval=bands(w @ change),
        errorDiff=float(mae.mean()),
        errorInterval=bands(w @ mae),
        improved=int((mae < 0).sum()),
        worse=int((mae > 0).sum()),
        samples=[
            dict(
                seed=seed,
                truth=float(y[i, 0]),
                base=base[i].tolist(),
                pair=pair[i].tolist(),
                admitted=[h[k]["262"] is not None for k in range(0, 8, 2)],
            )
            for i, (seed, h) in enumerate(hands.items())
        ],
    )


def run():
    main, extra, old, _ = groups()
    out = dict(exam=study(main), confirm=study(extra))
    with (ROOT / "Movimiento.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "estudio",
                "mano",
                "T90_simulado_s",
                "escena",
                "base_interna_s",
                "pareado_interno_s",
                "262_emite",
            ]
        )
        for bank, s in out.items():
            for row in s["samples"]:
                for i, kind in enumerate(["limpio", "luz", "movimiento", "ambos"]):
                    w.writerow(
                        [
                            bank,
                            row["seed"],
                            row["truth"],
                            kind,
                            row["base"][i],
                            row["pair"][i],
                            int(row["admitted"][i]),
                        ]
                    )
            print(
                bank,
                s["hands"],
                "movimiento",
                s["motionDiff"],
                s["motionInterval"],
                "error",
                s["errorDiff"],
                s["errorInterval"],
                s["observed"],
            )
    p = ROOT / "Relojes.json"
    if not p.exists():
        p.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    assert read(p) == out


if __name__ == "__main__":
    run()
