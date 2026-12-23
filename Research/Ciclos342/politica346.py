"""Política congelable. Solo los resultados del lector y las mediciones ópticas entran en decide."""

import json
from functools import lru_cache

import numpy as np
import torch

from red345 import infer, restore
from tejido343 import HERE, B


@lru_cache
def models(group):
    torch.set_num_threads(1)
    return [restore(HERE / "pesos" / f"{group}{i}.npz") for i in range(4)]


def predict(z, corrected=True):
    key, group = ("x", "corregido") if corrected else ("x0", "directo")
    return infer(models(group), z[key])


def adequate(z):
    return z["valid"] & (z["support"] >= 0.5) & (z["conflict"] < 4.0)


def limits(z, p):
    truth = z["truth"]
    valid = adequate(z)
    active = truth > 0
    time = p["t"]
    score = p["score"]
    joint = active & (abs(time - truth) < 0.5) & ((time >= 8) == (truth >= 8))
    # Elegir el veto menos costoso conservando >= 75% de aciertos disponibles.
    viable = []
    for cut in np.r_[-100, np.unique(score[valid])]:
        keep = valid & (score >= cut)
        good = int((joint & keep).sum())
        if good < 0.75 * (valid & joint).sum():
            continue
        alarms = int((keep & ~active).sum())
        big = int((keep & active & (abs(time - truth) >= 1)).sum())
        viable.append((good - 2 * alarms - 0.25 * big, good, -alarms, float(cut)))
    soft = max(viable)[-1]
    # Al ampliar se exige superar incluso el control mejor puntuado en calibración.
    strong = max(soft, float(score[valid & ~active].max()) + 0.05)
    return {
        "soft": soft,
        "strong": strong,
        "eligible": int(valid.sum()),
        "positives": int((valid & active).sum()),
        "correct": int((valid & joint).sum()),
        "afterVeto": int((valid & joint & (score >= soft)).sum()),
        "alarmAfterVeto": int((valid & ~active & (score >= soft)).sum()),
        "afterHigh": int((valid & joint & (score >= strong)).sum()),
    }


def calibrate():
    with np.load(B / "cal.npz", allow_pickle=False) as z:
        p = predict(z)
        u = predict(z, False)
        result = {"corrected": limits(z, p), "direct": limits(z, u)}
        assert len(z["truth"]) == 300
        for group, data in (("corrected", p), ("direct", u)):
            mask = z["valid"] & (z["truth"] > 0)
            result[group]["mae"] = float(abs(z["truth"] - data["t"])[mask].mean())
    (HERE / "Politica346.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(result)


def decide(base, side, z, p, cfg):
    # Se conserva el instante histórico cuando lo hay para no borrar alarmas por anticipación.
    ok = bool(z["valid"] and z["support"] >= 0.5 and z["conflict"] < 4)
    match = ok and (base is None or abs(z["start"] - base["onset"]) <= 0.1)
    passed = match and p["score"] >= cfg["soft"]
    high = match and p["score"] >= cfg["strong"]
    prior = (
        None
        if not base
        else {"t": float(base["t90"]), "at": float(base["at"]), "side": int(side)}
    )
    t = float(p["t"])
    if not np.isfinite(t) or not 0 <= t <= 9.875:
        raise ValueError("Fecha fuera de dominio")
    estimate = {
        "t": t,
        "at": prior["at"] if prior else float(z["start"]) + 9.9,
        "side": 1 if t >= 8 else -1,
    }
    timeOnly = estimate if prior and match else prior
    strict = estimate if prior and passed else None
    expanded = strict if prior else (estimate if high else None)
    return {
        "base": prior,
        "fecha": timeOnly,
        "estricto": strict,
        "amplio": expanded,
        "libre": estimate if passed else None,
    }


if __name__ == "__main__":
    calibrate()
