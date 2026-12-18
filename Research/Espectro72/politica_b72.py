"""72B conserva la cifra de A solo si tiene apoyo bajo otras explicaciones físicas."""

import numpy as np
from capas66 import save, sha

from banco72 import HERE
from inferir72 import load
from lotes72 import DEV, read, table
from politica72 import POLICY, checked, decide
from robustez72 import MODES, compute, load_inputs
from senales72 import describe

FROZEN = HERE / "PoliticaB.json"


def certify(a, h):
    # El desafío colineal del 10 % explora no identificabilidad y se registra por separado.
    use = [j for j, k in enumerate(MODES) if k != "dirección"]
    scores = np.array(h["vote"])[use]
    t = np.array(h["times"])[use]
    d = np.array(h["remaining"])[use]
    if not all(np.isfinite(r).all() for r in (scores, t, d)):
        return "incompleto"
    if min(a["rbWeak"], a["greenWeak"], a["rgbWeak"]) < 1.5:
        return "una red discrepa"
    if min(h["views"][MODES.index("media dosis")]) < 0.5 or scores.min() <= 0 or scores.mean() < 1.8:
        return "sensible a la iluminación"
    if d.max() >= 0.10:
        return "déficit inestable"
    if np.ptp(t) > 0.75:
        return "reloj inestable"
    return None


def sources():
    checked()
    keys = [
        "PlanB.md",
        "confirmar72.py",
        "politica_b72.py",
        "lotes_b72.py",
        "robustez72.py",
        "local72.py",
        "lector_b72.py",
    ]
    return {**{k: sha(HERE / k) for k in keys}, "72A": sha(POLICY)}


def verify():
    if read(FROZEN)["sources"] != sources():
        raise ValueError("Cambió un archivo de la confirmación")


def select():
    import torch

    torch.set_num_threads(2)
    if FROZEN.exists():
        raise FileExistsError(FROZEN)
    nets = load()
    cfg = checked()
    report = {}
    for name in DEV:
        candidates = {}
        rows = {}
        for r, b, p, h in table(name):
            e, _ = decide(p.get("reference"), p.get("signal"), p["trial"], h, cfg)
            if e:
                key = r["key"]
                candidates[key] = describe(p["reference"], p["signal"], p["trial"], h)
                rows[key] = (b, r["T"], e["t90"])
        states = compute(nets, load_inputs(name, candidates))
        passed = [k for k, v in states.items() if not certify(candidates[k], v)]
        assert all(rows[k][1] is not None for k in passed)
        errors = [abs(rows[k][1] - rows[k][2]) for k in passed if not rows[k][0]]
        report[name] = dict(
            candidates=len(candidates),
            passed=len(passed),
            added=len(errors),
            hits=sum(v < 0.5 for v in errors),
            MAE=float(np.mean(errors)) if errors else None,
        )
    save(FROZEN, dict(development=report, sources=sources()))


if __name__ == "__main__":
    select()
