"""¿Descartar, corregir la cifra o conservarla? Las tres salidas se estudian aparte."""

import argparse
import json

import numpy as np

from banco671 import WORK
from evaluar671 import HERE, observe, scores, table, weights


def load(split):
    with np.load(WORK / f"{split}671.npz", allow_pickle=False) as a:
        return tuple(
            a[k]
            for k in (
                "bank",
                "family",
                "kind",
                "truth",
                "baseline",
                "proposal",
                "color",
            )
        )


def features(old, pred, model):
    t = (old - 5.0) / 3
    basis = [t, t * t, np.maximum(t - 0.5, 0), np.maximum(t - 0.82, 0)]
    if model == "mapas":
        for j in (0, 1):
            value, score = pred[:, j].T
            delta = np.clip(value - old, -0.75, 0.75)
            basis.extend([delta, score, delta * score, delta * t])
    return np.column_stack(basis)


def fit(old, pred, target, model):
    if model == "663C":
        return {"model": model}
    from sklearn.linear_model import HuberRegressor

    x = features(old, pred, model)
    m = HuberRegressor(epsilon=1.35, alpha=1, max_iter=1000).fit(x, target - old)
    return {"model": model, "bias": float(m.intercept_), "coeff": m.coef_.tolist()}


def apply(old, pred, card):
    if card["model"] == "663C":
        return old.copy()
    use = np.isfinite(old) & np.isfinite(pred).all((1, 2))
    x = features(old[use], pred[use], card["model"])
    change = np.clip(card["bias"] + x @ np.array(card["coeff"]), -0.25, 0.25)
    result = old.copy()
    result[use] = np.clip(old[use] + change, 0.001, 8.0)
    return result


def veto(old, pred, threshold):
    result = old.copy()
    c = pred[:, 2, 1]
    result[np.isfinite(c) & (c < threshold)] = np.nan
    return result


def train(data):
    from sklearn.model_selection import GroupKFold

    _, f, _, t, old, pred, _ = data
    select = (t <= 8) & np.isfinite(old)
    f, t, old, pred = [v[select] for v in (f, t, old, pred)]
    floor = float(pred[:, 2, 1].min() / 2)
    candidates = {}
    cards = {}
    for m in ["663C", "reloj", "mapas"]:
        out = np.full_like(old, np.nan)
        for a, b in GroupKFold(n_splits=5).split(old, t, f):
            assert not set(f[a]) & set(f[b])
            card = fit(old[a], pred[a], t[a], m)
            out[b] = apply(old[b], pred[b], card)
        candidates[m] = float(np.abs(t - out).mean())
        cards[m] = fit(old, pred, t, m)
    return {
        "umbral672": floor,
        "maeCV": candidates,
        "seleccion": min(candidates, key=candidates.get),
        "modelos": cards,
    }


def interval(t, f, old, result):
    sel = (t <= 8) & np.isfinite(old) & np.isfinite(result)
    if not sel.any():
        return [None] * 3
    delta = abs(result[sel] - t[sel]) - abs(old[sel] - t[sel])
    _, inv = np.unique(f[sel], return_inverse=True)
    num = np.bincount(inv, weights=delta)
    count = np.bincount(inv)
    rng = np.random.default_rng(673)
    draws = []
    for _ in range(20):
        sample = rng.integers(len(num), size=(100, len(num)))
        draws.extend(num[sample].sum(1) / count[sample].sum(1))
    return [delta.mean(), *np.quantile(draws, [0.025, 0.975])]


def report(data, plan, split):
    bank, f, _k, t, old, pred, color = data
    results = []
    candidates = {m: apply(old, pred, card) for m, card in plan["modelos"].items()}
    for v in candidates.values():
        assert np.array_equal(np.isfinite(old), np.isfinite(v))
    candidates["veto672"] = veto(old, pred, plan["umbral672"])
    for name in ["sinCopias", *np.unique(bank)]:
        sel = (bank != "copia") if name == "sinCopias" else bank == name
        for model, out in candidates.items():
            fields = scores(t[sel], old[sel], out[sel], f[sel])
            diff, low, high = interval(t[sel], f[sel], old[sel], out[sel])
            results.append(
                dict(
                    banco=name,
                    modelo=model,
                    **fields,
                    cambioMAE=diff,
                    p025=low,
                    p975=high,
                )
            )
    table(WORK / f"Reloj673-{split}.csv", results)
    desc = []
    for label, sel in [
        ("aciertos", abs(old - t) < 0.5),
        ("falsasAlarmas", np.isinf(t)),
        ("anticipadas", (t > 8) & np.isfinite(t)),
    ]:
        ids = sel & (bank != "copia") & np.isfinite(old)
        if ids.any():
            desc.append(
                {
                    "tipo": label,
                    "n": ids.sum(),
                    "errorColorMediano": np.median(color[ids, 2]),
                    "confianzaMediana": np.median(pred[ids, 2, 1]),
                }
            )
    table(WORK / f"Diagnostico672-{split}.csv", desc)
    return results


def decision(rows, plan):
    data = {r["modelo"]: r for r in rows if r["banco"] == "sinCopias"}
    a, b, c = data["663C"], data["veto672"], data[plan["seleccion"]]
    return {
        "vetoConservaYCorrige": bool(
            a["cifras"] == b["cifras"]
            and (a["fp"] + a["anticipadas"]) > (b["fp"] + b["anticipadas"])
        ),
        "relojMejora": bool(
            c["cambioMAE"] <= -0.005
            and c["p975"] < 0
            and c["aciertos"] >= a["aciertos"]
            and c["aciertosLentos"] >= a["aciertosLentos"]
        ),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("split", choices=["cal", "test", "replica"])
    args = ap.parse_args()
    path = WORK / "Ajuste673.json"
    if args.split == "cal":
        plan = train(load("cal"))
        path.write_text(json.dumps(plan, indent=2, allow_nan=False) + "\n")
        print(plan["seleccion"], plan["maeCV"])
    else:
        plan = json.loads(path.read_text())
        if args.split == "replica":
            import torch

            torch.set_num_threads(4)
            observe("replica", weights(HERE / "nube/pesos"))
        results = report(load(args.split), plan, args.split)
        verdict = decision(results, plan)
        (WORK / f"Decision673-{args.split}.json").write_text(
            json.dumps(verdict, indent=2) + "\n"
        )
        print(verdict)
