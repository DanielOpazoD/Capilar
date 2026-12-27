"""Solo extender 74B cuando los especialistas y el juez de color lo admitan."""

import json

from capas66 import sha

from bancos75 import HERE
from calibrar75 import corrected
from politica75 import FROZEN as PRIOR
from politica75 import calibration, secure
from politica75 import verify as primary

FROZEN = HERE / "PoliticaB.json"


def sources():
    primary()
    return {
        "75": sha(PRIOR),
        **{
            k: sha(HERE / k)
            for k in (
                "PlanB.md",
                "CriteriosB.md",
                "reserva75.py",
                "vigilancia75.py",
                "filtro75.py",
                "vigilancia.npz",
                "Vigilancia.json",
                "politica_b75.py",
                "lector_b75.py",
                "evaluar_b75.py",
            )
        },
    }


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Cambió la política secundaria")


def supplementary(q, x, d, j):
    if not (d and x and q and j):
        return "sin señal"
    if (
        q["quality"] < 0.75
        or q["clip"] > 0.18
        or q["delta"] > 0.3
        or q["regions"] < 9
        or q["support"] < 12
    ):
        return "seguimiento"
    if (
        not 1 <= d["t"] <= 9.5
        or d["spread"] > 0.35
        or d["fail"] > 0.50
        or abs(d["t"] - x["t"]) > 0.50
    ):
        return "relojes"
    if d["vote"] < 2.0 or d["upper"] >= 0.09 or len(d["trials"]) != 3:
        return "voto"
    # El mismo detector debe seguir defendiendo el cruce cuando se deshace la
    # posible iluminación. El límite de color es relativo al déficit inicial.
    if j["z"] < 2.8 or j["minZ"] < 1.5 or j["upper"] >= 0.10:
        return "juez de color"
    if any(
        v["vote"] < 1.10 or abs(v["t"] - d["t"]) > 0.75 or v["upper"] >= 0.11
        for v in d["trials"]
    ):
        return "luz"
    if q["legacy"] < 1.4 or min(x["green"], x["rgb"]) < 0.4 or x["rb"] < 0.25:
        return "color"
    return None


def decide(old, q, x, d, j):
    if old:
        return old, "referencia"
    reason = secure(q, x, d)
    name = "regla de 75"
    if reason:
        reason = supplementary(q, x, d, j)
        if reason:
            return None, reason
        name = "juez de color"
    t = corrected(x, d, calibration()) if d["t"] < 5.5 else d["t"]
    if not 0.5 <= t <= 9.90:
        return None, "fuera de ventana"
    a = q["start"]
    return dict(t90=t, onset=a, at=a + 9.90, reviewAt=a + 9.90), name


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")
