"""Desarrollo con ajuste de 69, calibración con 144 manos separadas y una comprobación de límites."""

from capas66 import save
from evaluar61 import score

from bandas70 import calibration, supervised
from lotes70 import table
from politica70 import POLICY, decide, expanded, profile, sources


def build(preview=False):
    from banco70 import SETS
    from seguridad70 import IDS, NAME

    SETS[NAME] = IDS
    if POLICY.exists():
        raise FileExistsError("La política ya está cerrada")
    # Una guarda frente al máximo de los controles con señal suficiente de desarrollo.
    risks = []
    for r, _, p in table("69-ajuste"):
        if not p["signal"]:
            continue
        a = profile(p["reference"], p["signal"])
        if a["reliable"] and r["T"] is None:
            risks.append(a["value"])
    threshold = max(2.60, max(risks) + 0.24)
    regular, specific = [], []
    for r, _, p, target in supervised("calibra"):
        if not p["signal"]:
            continue
        a = profile(p["reference"], p["signal"])
        record = r["seed"], target, a["p"]
        regular.append(record)
        if a["tier"]:
            specific.append((r["seed"], target, expanded(a, p["signal"])))
    assert len({r[0] for r in regular}) == 144
    general = calibration(regular)
    try:
        tier = calibration(specific)
        fallback = False
    except ValueError:
        tier = general
        fallback = True
    cfg = dict(
        sources=sources(),
        active=False,
        enabled=True,
        maximum=max(risks),
        threshold=threshold,
        reserve=0.015,
        calibration=general,
        tier=tier,
        fallback=fallback,
        checks={},
    )
    partitions = ["69-ajuste", "verifica", "calibra", "69-limites"]
    if not preview:
        partitions.append(NAME)
    for name in partitions:
        checks = []
        for r, _, p in table(name):
            trial, why = decide(p["reference"], p["signal"], cfg)
            checks.append(score(r, trial))
        cfg["checks"][name] = {k: sum(e[k] for e in checks) for k in ("valid", "hit", "fp")}
    cfg["enabled"] = not any(s["fp"] for s in cfg["checks"].values())
    if not preview:
        save(POLICY, cfg)
    print({k: v for k, v in cfg.items() if k != "sources"})


if __name__ == "__main__":
    import sys

    build("--previa" in sys.argv)
