"""Selección congelable. La ruta de servicio se mantiene aislada."""

import json
from functools import lru_cache

from capas66 import sha
from politica_b74 import FROZEN as PRIOR
from politica_b74 import verify as previous

from bancos75 import HERE
from calibrar75 import corrected

FROZEN = HERE / "Politica.json"


def sources():
    previous()
    files = (
        "Plan.md",
        "Diseno.md",
        "bancos75.py",
        "entrenar75.py",
        "red75.py",
        "inferir75.py",
        "validar75.py",
        "Entrenamiento.json",
        "Pruebas.json",
        "Desarrollo.json",
        "Cinetica.json",
        "cinetica.npz",
        "cinetica75.py",
        "prefijo75.py",
        "calibrar75.py",
        "referencia75.py",
        "luces75.py",
        "perfiles75.py",
        "predecir75.py",
        "politica75.py",
        "lector75.py",
        "evaluar75.py",
        "releer75.py",
        "pares75.py",
        "contrastar75.py",
        "margen75.py",
        "Criterios.md",
    )
    return {"74B": sha(PRIOR), **{k: sha(HERE / k) for k in files}}


def verify():
    if json.loads(FROZEN.read_text()) != sources():
        raise ValueError("Cambió la política tras el cierre")


@lru_cache
def calibration():
    return json.loads((HERE / "Desarrollo.json").read_text())["beta"]


def rate(k):
    return bool(
        k["at"] is not None
        and k["observed"] is not None
        and k["at"] < k["observed"]
        and abs(k["prediction"] - k["observed"]) < 0.5
        and k["velocity"] > 0.2
        and k["velocity"] >= k["prior"]
    )


def common(q, x, d):
    if not d or not q or not x:
        return "falta de señal utilizable"
    if (
        q["quality"] < 0.75
        or q["delta"] > 0.30
        or q["clip"] > 0.18
        or q["regions"] < 9
        or q["support"] < 12
    ):
        return "seguimiento insuficiente"
    t = d["t"]
    if q["snr"] < 6 or q["initial"] < 4 or d["optics"]["initial"] < 10:
        return "contraste insuficiente"
    if (
        not 1 <= t <= 9.5
        or abs(t - x["t"]) > 0.35
        or d["spread"] > 0.35
        or d["mad"] > 0.30
        or d["fail"] > 0.42
    ):
        return "desacuerdo entre relojes"
    if (
        d["upper"] >= 0.05
        or x["upper"] >= 0.055
        or d["probability"] < 0.70
        or d["terminal"] > 0.04
    ):
        return "recuperación incompleta o incierta"
    if (
        d["vote"] < 2.65
        or x["evidence"] < 3.0
        or x["stress"] < 2.45
        or len(d["trials"]) != 3
    ):
        return "evidencia insuficiente de cruce"
    return None


def secure(q, x, d):
    why = common(q, x, d)
    if why:
        return why
    t = d["t"]
    k = d["kinetic"]
    chrom = d["optics"]["chrom"]
    rapid = t < 3.5
    if (
        min(a["vote"] for a in d["trials"]) < 1.5
        or max(a["upper"] for a in d["trials"]) >= 0.065
        or max(abs(a["t"] - t) for a in d["trials"]) > (0.35 if rapid else 0.65)
    ):
        return "sensibilidad a la iluminación"
    if rapid:
        # Una vista entrenada en lentos tiene menos peso en el intervalo rápido.
        if (
            q["legacy"] < 2.20
            or min(x["rgb"], x["green"]) < 0.40
            or x["rb"] < -0.50
            or abs(chrom) > 0.10
        ):
            return "contraste cromático insuficiente"
        if not rate(k) or abs(t - k["observed"]) >= 0.50 or d["fail"] > 0.30:
            return "cinética inicial incompatible"
    elif t < 6:
        if (
            min(x["rgb"], x["green"]) < 1.0
            or x["rb"] < 0.50
            or abs(chrom) > 0.14
            or q["legacy"] < 2.65
        ):
            return "contraste cromático insuficiente"
        if (
            d["joint"] < 2.8
            or d["vote"] < 3.0
            or x["stress"] < 3.0
            or x["error"] > 0.32
            or k["vote"] < 1.0
        ):
            return "desacuerdo entre familias"
    else:
        if (
            q["initial"] < 12
            or x["rb"] < 1.2
            or min(x["rgb"], x["green"]) < 1.2
            or q["legacy"] < 2.2
            or abs(chrom) > 0.10
        ):
            return "contraste cromático insuficiente"
        if not rate(k) or abs(k["observed"] - t) > 0.75 or x["stress"] < 2.80:
            return "cinética final incompatible"
    return None


def decide(old, q, x, d):
    if old:
        # Conservar la hora original para detectar anticipos. Solo revisar
        # las lecturas del rango corto con una mezcla parcial, al cierre.
        if not d or not x or old["t90"] >= 5.5:
            return old, "lectura conservada"
        t = corrected(x, d, calibration()) + q["start"] - old["onset"]
        if not 0.5 <= t <= 9.90 or abs(t - old["t90"]) > 1.0:
            return old, "lectura conservada"
        point = dict(
            old, t90=0.5 * (old["t90"] + t), reviewAt=max(old["at"], q["start"] + 9.90)
        )
        point.pop("uncertainty", None)
        return point, "revisión al cierre"
    reason = secure(q, x, d)
    if reason:
        return None, reason
    t = corrected(x, d, calibration()) if d["t"] < 5.5 else d["t"]
    if not 0.5 <= t <= 9.90:
        return None, "tiempo fuera de la ventana"
    start = q["start"]
    return dict(
        t90=t, onset=start, at=start + 9.90, reviewAt=start + 9.90
    ), "lectura adicional"


if __name__ == "__main__":
    with FROZEN.open("x") as f:
        json.dump(sources(), f, indent=2)
        f.write("\n")
