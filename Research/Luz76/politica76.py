"""Permiso de medir y cálculo del tiempo. Sin acceso a casos, identidades ni tiempos verdaderos."""

import json

from capas66 import sha
from politica_c75 import FROZEN as PREVIOUS
from politica_c75 import verify as prior

from bancos76 import HERE

FROZEN = HERE / "Politica.json"


def sources():
    prior()
    files = (
        "Plan.md",
        "Diseno.md",
        "Criterios.md",
        "bancos76.py",
        "entorno.sh",
        "serie.sh",
        "temprana76.py",
        "referencia76.py",
        "archivo76.py",
        "red76.py",
        "entrenar76.py",
        "inferir76.py",
        "validar76.py",
        "Entrenamiento.json",
        "Pruebas.json",
        "mapa76.py",
        "mapa.npz",
        "Mapa.json",
        "perfiles76.py",
        "predecir76.py",
        "selector76.py",
        "Selector.json",
        "politica76.py",
        "lector76.py",
        "evaluar76.py",
        "releer76.py",
        "estabilidad76.py",
        "auditoria76.py",
        "verificar76.py",
        "sensibilidad76.py",
    )
    return {"75C": sha(PREVIOUS), **{f: sha(HERE / f) for f in files}}


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Los archivos difieren de la versión fijada")


def gates(q, x, d, j, z, route):
    if not (q and x and d and j and z and route):
        return ["señal insuficiente"]
    t = route["t"]
    # Se tolera más incertidumbre temporal en la cola lenta solo si también
    # persiste la evidencia espacial bajo intervenciones y el juez independiente.
    stable_late = (
        t >= 7.0 and j["minZ"] >= 1.50 and j["upper"] < 0.105 and z["minMap"] >= 0.35
    )
    tests = [
        (
            "seguimiento inestable",
            not q["interrupted"]
            and q["quality"] >= 0.75
            and q["clip"] <= 0.18
            and q["delta"] <= 0.30
            and q["regions"] >= 9
            and q["support"] >= 12,
        ),
        (
            "contraste débil",
            q["initial"] >= 10
            and q["legacy"] >= 1.40
            and q["snr"] >= 5
            and d["optics"]["initial"] >= 14,
        ),
        (
            "evidencia de cruce insuficiente",
            d["vote"] >= 2.0
            and x["evidence"] >= 2.25
            and z["vote"] >= 2.0
            and z["probability"] >= 0.72
            and z["upper"] < 0.085,
        ),
        (
            "gradientes incompatibles",
            z["shape"] >= 1.0
            and z["gradient"] >= 1.0
            and z["maxTail"] < 0.07
            and j["z"] >= 3.0
            and min(x["green"], x["rgb"]) >= 0.5
            and x["rb"] >= 0.25
            and abs(d["optics"]["chrom"]) <= 0.13,
        ),
        (
            "luz alternativa plausible",
            len(z["tests"]) == 6
            and x["stress"] >= 2.40
            and z["minVote"] >= 1.10
            and z["minShape"] >= 0.40
            and z["maxUpper"] < 0.105
            and z["maxTime"] < 0.60,
        ),
        (
            "tiempo incierto",
            1 <= t <= 9.5
            and z["spread"] <= 0.55
            and z["fail"] <= (0.60 if stable_late else 0.45)
            and abs(t - x["t"]) <= 0.65
            and abs(t - d["t"]) <= 0.65,
        ),
    ]
    return [why for why, ok in tests if not ok]


def revision(old, q, x, d, z, route):
    if not route or not old or not q:
        return None
    # Para tiempos largos, el ajuste de sesgo perjudicó la validación cruzada.
    key = "t" if old["t90"] < 5.5 else "mix"
    adjusted = route[key] + q["start"] - old["onset"]
    if not 0.5 <= adjusted <= 9.90 or abs(old["t90"] - adjusted) > 1.25:
        return None
    return 0.5 * (old["t90"] + adjusted)


def decide(old, q, x, d, j, z, route):
    if old:
        t = revision(old, q, x, d, z, route)
        if t is None:
            return old, "lectura conservada"
        # Revisar una cifra al cierre no elimina la primera hora de emisión.
        e = dict(
            old, t90=t, reviewAt=max(old.get("reviewAt", old["at"]), q["start"] + 9.90)
        )
        e.pop("uncertainty", None)
        return e, "revisión al cierre"
    why = gates(q, x, d, j, z, route)
    if why:
        return None, why[0]
    at = q["start"] + 9.90
    return dict(
        t90=route["t"], onset=q["start"], at=at, reviewAt=at
    ), "cruce con evidencia espacial"


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")
