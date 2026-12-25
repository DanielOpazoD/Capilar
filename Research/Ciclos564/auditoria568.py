"""Auditoría descriptiva tras la apertura. No recalibra ni cambia la decisión."""

import json
from collections import Counter

import numpy as np
from scipy.stats import rankdata
from lotes564 import HERE


def by_hand(d, mask):
    assert np.array_equal(
        d["crf"][mask].reshape(-1, 3), np.tile([0, 18, 28], (mask.sum() // 3, 1))
    )
    seed = d["seed"][mask].reshape(-1, 3)
    assert np.all(seed == seed[:, 0:1]) and len(set(seed[:, 0])) == len(seed)
    y = d["y"][mask].reshape(-1, 3)[:, 0]
    panel = d["panel"][mask][::3]
    r = np.random.default_rng(568232)
    n = len(y)
    p = np.tile(np.arange(n), (10000, 1))
    for s in np.unique(panel):
        ix = np.flatnonzero(panel == s)
        p[:, ix] = ix[np.argsort(r.random((len(p), len(ix))), axis=1)]
    b = r.integers(n, size=p.shape)

    def rank(x, y):
        def norm(x):
            u = rankdata(x, axis=-1)
            den = np.maximum(1e-9, u.std(axis=-1, keepdims=True))
            return (u - u.mean(axis=-1, keepdims=True)) / den

        return np.mean(norm(x) * norm(y), axis=-1)

    def trial(key):
        a = d[key][mask].reshape(-1, 3)
        x = a.mean(1)
        swapped = abs(a[None, :, :] - y[p, None]).mean((1, 2))
        return dict(
            MAE=float(np.mean(abs(a - y[:, None]))),
            intercambio=float(swapped.mean()),
            orden=float(rank(x, y)),
            IC=np.quantile(rank(x[b], y[b]), [0.025, 0.975]).tolist(),
        )

    return {key: trial(key) for key in ("memory", "time568", "tiempo0", "tiempo3")}


def compare(d, main):
    mask = main & d["visible"] & (d["y"] >= 6)
    a = np.flatnonzero(mask)
    twin = a + 3
    assert (d["seed"][a] == d["seed"][twin]).all() and (
        d["case"][twin] == "detenida"
    ).all()
    layer = [mask]
    reasons = {}
    filters = [
        (
            "seguimiento",
            d["tracked"]
            & (d["contact"] > 0.58)
            & (d["zones"] >= 4)
            & (d["mass"] > 0.15),
        ),
        ("blanqueamiento", (d["evento"] > 0.85) & (d["event"] > 0.65)),
        ("ventana", (d["time568"] >= 0.6) & (d["time568"] < d["end"] - 0.12)),
        ("evidencia", (d["pausa"] < 0.4) & (d["cruce"] > 0.55)),
        (
            "concordancia",
            (abs(d["time568"] - d["tiempo"]) < 0.85) & (d["tiempoSD"] < 0.72),
        ),
    ]
    ctrl = main & d["control"]
    for name, ok in filters:
        assert ok.ndim == 1
        layer.append(layer[-1] & ok)
        ctrl = ctrl & ok
        reasons[name] = dict(lentos=int(layer[-1].sum()), controles=int(ctrl.sum()))
    assert (layer[-1] == (mask & d["eligible568"])).all()
    reasons["decision"] = dict(
        lentos=int(np.isfinite(d["pred568"][mask]).sum()),
        controles=int(np.isfinite(d["pred568"][main & d["control"]]).sum()),
    )
    per = {}
    for c in [0, 18, 28]:
        i = a[d["crf"][a] == c]
        correct = abs(d["time568"][i] - d["y"][i]) < 0.5
        per[c] = dict(
            n=len(i),
            identidad=int(d["anatomy"][i].sum()),
            tiempo=int(correct.sum()),
            ambos=int((correct & d["anatomy"][i]).sum()),
            ordenPares=int((d["confidence"][i] > d["confidence"][i + 3]).sum()),
            ambosPreseleccion=int(
                (d["eligible568"][i] & d["eligible568"][i + 3]).sum()
            ),
        )
    return dict(acumulado=reasons, porFormato=per, individual=by_hand(d, mask))


def main():
    d = dict(np.load(HERE / "Examen568.npz", allow_pickle=False))
    prefix = json.loads((HERE / "Prefijos567.json").read_text())
    out = {
        k: compare(d, mask)
        for k, mask in [
            ("principal", d["panel"] != "bifurca"),
            ("bifurca", d["panel"] == "bifurca"),
        ]
    }
    diff = np.array(
        [np.array(e["primeraDiferencia"]) - 30 * e["corte"] for e in prefix]
    )
    out["separacion"] = dict(
        medianaCuadros=np.median(diff, axis=0).tolist(),
        minMax=np.quantile(diff, [0, 1], axis=0).tolist(),
    )
    out["fallos"] = [
        dict(
            semilla=int(d["seed"][i]),
            formato=int(d["crf"][i]),
            prediccion=float(d["pred568"][i]),
            fraccion=float(d["actual"][i]),
            puntuacion=float(d["confidence"][i]),
            puntuacionDelPar=float(d["confidence"][i - 3]),
            evidenciaCruce=float(d["cruce"][i]),
        )
        for i in np.flatnonzero(d["control"] & np.isfinite(d["pred568"]))
    ]
    r = json.loads((HERE / "Transferencia568.json").read_text())
    out["filtroCamara"] = {
        k: dict(
            Counter(e["camara"]["motivo"] for e in p["casos"] if e["kind"] == "llega")
        )
        for k, p in r.items()
    }
    (HERE / "Auditoria568.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(out["principal"])
    print(out["bifurca"]["acumulado"], out["filtroCamara"])


if __name__ == "__main__":
    main()
