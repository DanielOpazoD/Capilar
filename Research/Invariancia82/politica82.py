"""Ajustar la política en desarrollo y ejecutarla sin etiquetas ni tiempos verdaderos."""

import json
from functools import lru_cache
import numpy as np
from banco82 import HERE, HOME
from selector82 import learn, votes


def clocks(v):
    t, corrected, learned, med, legacy, old, mode = v[:, :7].T
    return np.column_stack(
        [
            corrected,
            med,
            learned,
            0.5 * (learned + corrected),
            0.55 * corrected + 0.45 * old,
            0.5 * (mode + med),
            t,
        ]
    )


def scores(v):
    (
        gate,
        scatter,
        ready,
        align,
        margin,
        linear,
        cls,
        close,
        sd,
        delta,
        peak,
        width,
        prior,
        adv,
    ) = v[:, 7:].T
    # La evidencia procede de redes correlacionadas. No sumar como probabilidades.
    evidence = 0.55 * cls + 0.45 * linear
    support = gate.clip(-5, 5) + 2 * (ready - 0.5)
    agreement = peak - width - sd - 0.5 * delta - scatter - align
    optical = np.tanh(margin / 3)
    return np.column_stack(
        [
            evidence + 0.48 * support + 0.55 * close + 1.25 * agreement,
            evidence + 0.25 * support + 0.95 * close + 2 * agreement + 0.55 * optical,
            0.5 * evidence + support + close + 1.8 * agreement + 0.6 * prior,
            evidence
            + 0.3 * support
            + 0.65 * close
            + agreement
            + 0.55 * np.tanh(20 * adv),
            evidence + 0.4 * support + 1.3 * close + 2.3 * agreement + 0.80 * optical,
        ]
    )


def eligible(v):
    t = v[:, 3]
    (
        gate,
        scatter,
        ready,
        align,
        margin,
        linear,
        cls,
        close,
        sd,
        delta,
        peak,
        width,
        prior,
        adv,
    ) = v[:, 7:].T
    return (
        (gate > -0.6)
        & (ready > 0.30)
        & (scatter < 0.85)
        & (sd < 0.65)
        & (peak > 0.26)
        & (t >= 1.0)
        & (t <= 9.55)
    )


@lru_cache
def policy():
    return json.loads((HERE / "Politica.json").read_text())


def decide(base, start, v, r):
    if v is None:
        return base, "sin perfil"
    a = v[None]
    t = float(clocks(a)[0, r["clock"]])
    if base:
        if (
            r["weight"]
            and abs(t - base["t90"]) <= 0.6
            and abs(start - base["onset"]) <= 0.10
            and v[15] < 0.5
            and v[8] < 0.6
            and v[17] > 0.32
            and v[7] > -0.25
            and 1 <= t <= 9.55
        ):
            b = base["t90"] + r["weight"] * (t - base["t90"])
            return dict(t90=b, onset=start, at=start + 9.9), "revisada"
        return base, "conservada"
    if not eligible(a)[0]:
        return None, "evidencia o concordancia insuficiente"
    if not 1 <= t <= 9.55:
        return None, "fuera de ventana"
    if scores(a)[0, r["route"]] <= r["cut"]:
        return None, "margen insuficiente"
    return dict(t90=t, onset=start, at=start + 9.9), "nueva"


def develop(rr, z, old, phys, net):
    rows = [r for r in rr if r["idx"] is not None]
    assert len(net) == len(rows) and all(i == r["idx"] for i, r in enumerate(rows))
    # Las manos de prueba de la ronda 81 ahora son de desarrollo, nunca las de 82.
    train = np.array([r["seed"] < 3660000 for r in rows])
    cal = ~train
    assert not set(
        r["seed"] for r in rows if r["idx"] is not None and train[r["idx"]]
    ) & set(r["seed"] for r in rows if cal[r["idx"]])
    y = np.array([r["T"] or 0 for r in rows])
    t = np.array([r["T"] + r["start"] - r["onset"] if r["T"] else -1 for r in rows])
    before = np.array([(r["base"] or {}).get("t90", 0) for r in rows])
    onset = np.array(
        [abs(r["base"]["onset"] - r["onset"]) if r["base"] else 0 for r in rows]
    )
    w = learn(z[train], old[train], phys[train], net[train], t[train])
    v = votes(z, old, phys, net, w)
    possible = eligible(v)
    negative = (t <= 0) | (t > 9.9)
    veto = possible & negative
    assert veto.any()
    rules = []
    # Pares verdaderos de calibración, propiedad que no se usa para la inferencia.
    paired = {(r["seed"], r["slot"]): i for i, r in enumerate(rows) if "slot" in r}
    pairs = np.array(
        [
            (i, paired[s, 7])
            for (s, j), i in paired.items()
            if j == 2 and (s, 7) in paired
        ]
    )
    for route, sc in enumerate(scores(v).T):
        bound = float(sc[veto].max())
        cut = bound + 0.50
        admit = possible & (sc > cut) & (before == 0)
        assert not np.any(admit & negative)
        for clock, b in enumerate(clocks(v).T):
            window = (b >= 1) & (b <= 9.55)
            added = admit & window
            revise = (
                (before > 0)
                & (abs(b - before) <= 0.6)
                & (onset <= 0.10)
                & (v[:, 15] < 0.5)
                & (v[:, 8] < 0.6)
                & (v[:, 17] > 0.32)
                & (v[:, 7] > -0.25)
                & window
            )
            for weight in (0.0, 0.35, 0.65):
                new = np.where(
                    added, b, np.where(revise, before + weight * (b - before), before)
                )
                valid = (new > 0) & cal & ~negative
                err = abs(y - new)
                hit = valid & (err < 0.5)
                utility = (
                    np.where(err < 0.5, 1.0, -2.0) + 0.7 * np.clip(0.4 - err, -1, 0.4)
                ) * valid
                together = int(np.sum(hit[pairs].all(1)))
                objective = float((utility * (1 + 1.5 * (y >= 6))).sum() + together)
                rules.append(
                    dict(
                        route=route,
                        clock=clock,
                        weight=weight,
                        cut=cut,
                        margin=0.50,
                        score=objective,
                        valid=int(valid.sum()),
                        hits=int(hit.sum()),
                        pairs=together,
                        mae=float(err[valid].mean()) if valid.any() else None,
                        ntrain=int(train.sum()),
                        ncal=int(cal.sum()),
                        controls=int(veto.sum()),
                        slowMAE=float(err[valid & (y >= 6)].mean())
                        if (valid & (y >= 6)).any()
                        else None,
                        slowValid=int((valid & (y >= 6)).sum()),
                        slowHits=int((hit & (y >= 6)).sum()),
                        slowAdded=int((added & hit & (y >= 6)).sum()),
                    )
                )
    rules.sort(key=lambda a: -a["score"])
    np.savez_compressed(HERE / "selector.npz", **w)
    (HOME / "candidates.json").write_text(json.dumps(rules, indent=1))
    # Filtro de seguridad adoptado tras la primera comparación de desarrollo.
    # Mantener intactas las mediciones y exigir mejora también del error en lentos.
    known = cal & ~negative & (before > 0)
    slow = known & (y >= 6)
    previous_error = abs(before - y)

    def safe(r):
        return (
            r["weight"] == 0
            and r["slowAdded"] > 0
            and r["mae"] <= previous_error[known].mean()
            and r["slowMAE"] <= previous_error[slow].mean()
            and r["hits"] / r["valid"] >= (previous_error[known] < 0.5).mean()
            and r["slowHits"] / r["slowValid"] >= (previous_error[slow] < 0.5).mean()
        )

    return next(r for r in rules if safe(r))


if __name__ == "__main__":
    import torch
    from datos82 import get
    from inferir82 import load, predict

    torch.set_num_threads(3)
    rr, x, z, old, phys = get("dev82")
    v = predict(load(), x)
    np.save(HOME / "dev82-net.npy", v)
    rule = develop(rr, z, old, phys, v)
    print(rule)
    (HERE / "Politica.json").write_text(json.dumps(rule, indent=1))
