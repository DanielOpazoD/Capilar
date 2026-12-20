"""Evaluar opciones en desarrollo con los bancos fuera de pliegue, una única decisión."""

import sys, numpy as np
import grupos133 as groups
from arbol133 import fit
from motores133 import context, fit_all, mix
from puerta135 import gate, evidence


def utility(m):
    def count(v):
        return (
            v["hit"]
            - 0.55 * (v["valid"] - v["hit"])
            - 1.7 * v["large"]
            - 0.35 * v["valid"] * v["mae"]
        )

    return (
        count(m["all"])
        + 4 * count(m["middle"])
        + count(m["recent"])
        - 1e4 * m["all"]["new"]
    )


def train(new):
    dest = groups.ROOT / ("r135" if new else "r133")
    z = groups.dataset(new)
    models, d, pred, s = fit_all(z)
    print("lineales", len(d), flush=True)
    trees, tree = fit(context(z), z["ok"], z["fold"])
    scores, active = evidence(z, s, tree)
    comparison = {}
    for j in range(d.shape[1]):
        comparison[str(j)] = groups.metrics(z, z["cur"], d[:, j])
    alternatives = []
    from confianza135 import cross
    from motores133 import inputs

    options = {"cost": pred}
    if new:
        joint, logits = cross(z, d, inputs(z)[1])
        options["joint"] = np.column_stack([-logits, pred[:, d.shape[1] :]])
    for name, risk in options.items():
        for scale in (
            [0.0, 3.0, 6.0, 10.0, 16.0, 28.0]
            if name == "cost"
            else [1.0, 2.0, 4.0, 8.0]
        ):
            for blend in [0.55, 0.85, 1.0]:
                for correct in [0.0, 0.45, 0.85]:
                    clock = dict(scale=scale, blend=blend, correct=correct)
                    when, _ = mix(d, risk, **clock)
                    metric = groups.metrics(z, z["cur"], when)
                    alternatives.append(
                        dict(
                            method=name,
                            clock=clock,
                            metric=metric,
                            utility=utility(metric),
                        )
                    )
    selected = max(alternatives, key=lambda x: x["utility"])
    clock = selected["clock"]
    when, _ = mix(d, options[selected["method"]], **clock)
    variants = []
    for w in [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [0.5, 0.5, 0, 0],
        [0.5, 0, 0.5, 0],
        [0.5, 0, 0, 0.5],
        [0.25, 0.25, 0.25, 0.25],
    ]:
        for strength in [0.0, 0.5, 1.0]:
            rule = dict(weights=w, strength=strength)
            keep, possible, value = gate(z, scores, active, rule)
            # Se usan los peores negativos, nunca la duración, para fijar la apertura.
            hard = possible & ~z["ok"]
            cut = float(value[hard].max() + 0.06 * value.std())
            rule["cut"] = cut
            accept = keep | (possible & (value > cut))
            metric = groups.metrics(z, accept, when)
            variants.append(
                dict(
                    gate=rule,
                    metric=metric,
                    utility=utility(metric),
                    added=int((accept & ~z["cur"]).sum()),
                    lost=int((~accept & z["cur"]).sum()),
                )
            )
    best = max(variants, key=lambda x: x["utility"])
    rule = best["gate"]
    assert best["metric"]["all"]["new"] == 0
    policy = dict(
        models=models, trees=trees if rule["weights"][3] else [], clock=clock, gate=rule
    )
    if new:
        # Conservar el estimador adaptativo incluso si el promedio es mejor en desarrollo.
        policy["joint"] = joint
        policy["method"] = selected["method"]
    analysis = dict(
        profiles=len(d),
        hands=len(set(z["hands"])),
        fixed=comparison,
        timing=alternatives,
        admission=variants,
        winner=best,
        chosen=selected,
    )
    groups.write(dest / "Politica.json", policy)
    groups.write(dest / "Desarrollo.json", analysis)
    print(clock, best, flush=True)


if __name__ == "__main__":
    train("--base" not in sys.argv)
