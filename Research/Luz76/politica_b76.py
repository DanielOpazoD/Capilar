"""Hipótesis adicional. Requerir que el cruce persista en cada mapa, evaluar la hora aparte."""

import json
from statistics import median

from capas66 import sha

from bancos76 import HERE
from politica76 import FROZEN as FIRST
from politica76 import verify as primary

FROZEN = HERE / "PoliticaB.json"


def sources():
    primary()
    return {
        "76": sha(FIRST),
        **{
            k: sha(HERE / k)
            for k in (
                "Adicional.md",
                "PlanB.md",
                "politica_b76.py",
                "replica76.py",
                "extra.sh",
                "evaluar_b76.py",
                "lector_b76.py",
            )
        },
    }


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("La regla adicional cambió")


def qualify(q, x, d, j, z, s):
    if not (q and x and d and j and z and s) or len(z["tests"]) != 6:
        return
    t = s["t"]
    if not (
        q["quality"] >= 0.75
        and q["clip"] <= 0.18
        and q["delta"] <= 0.30
        and q["regions"] >= 9
        and q["support"] >= 12
        and not q["interrupted"]
        and q["initial"] >= 10
        and 1.0 <= t <= 9.5
        and z["spread"] <= 0.45
        and z["fail"] <= 0.45
        and min(z["vote"], d["vote"], x["evidence"]) >= 1.8
        and min(x["rgb"], x["green"]) >= 0.50
        and x["rb"] >= 0.25
        and abs(x["t"] - t) <= 0.55
        and abs(d["t"] - t) <= 0.55
    ):
        return
    if t < 4:
        # La cinética rápida puede ocultarse en los primeros fotogramas.
        # Pedir la confirmación de los tres detectores en las seis intervenciones.
        if (
            min(z["minShape"], z["minVote"], z["minMap"]) >= 1.0
            and j["z"] >= 2.5
            and z["maxUpper"] < 0.06
            and z["maxTime"] < 0.5
            and x["stress"] >= 2.0
            and q["legacy"] >= 2.0
        ):
            return "rápido estable"
        return
    if not (
        q["snr"] >= 5
        and q["legacy"] >= 1.4
        and abs(d["optics"]["chrom"]) <= 0.13
        and x["stress"] >= 1.8
    ):
        return
    if not (
        z["gradient"] >= 2
        and j["z"] >= 2.2
        and z["maxTail"] < 0.075
        and z["maxUpper"] < 0.105
        and min(z["minMap"], z["minVote"], z["minShape"]) >= 0.50
    ):
        return
    # Limitar el desplazamiento típico y el peor bajo hipótesis adversas.
    shifts = [abs(v["t"] - z["t"]) for v in z["tests"]]
    if max(shifts) < 1.0 and median(shifts) < 0.50:
        return "mapa persistente"


def extend(old, q, x, d, j, z, s):
    if old:
        return old, None
    why = qualify(q, x, d, j, z, s)
    if not why:
        return None, None
    at = q["start"] + 9.90
    return dict(t90=s["t"], onset=q["start"], at=at, reviewAt=at), why


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")
