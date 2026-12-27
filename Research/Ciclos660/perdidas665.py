"""Auditoría descriptiva del lector 663C tras cerrar ambas decisiones.

Cada exclusión aislada se calcula manteniendo todos los demás criterios.
La auditoría nunca devuelve fechas al lector ni cambia la selección.
"""

import csv
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from perfil656 import FIELDS

import color660
import decision663
import fusion662
from banco660 import CAMERAS, CONFIRM, EXAM, WORK, cached, rows


def inspect(bank):
    a, f, g, h, k, s, u, r = cached(bank)
    v, c = fusion662.load_observations(bank)
    history = fusion662.evidence(a, f, g, h, k, s, u, r)
    d, j, m, prev, b641, old, prior, ok = history
    w = fusion662.compute(f, g, h, d, k, j, u, r, m, v, c)
    frozen = decision663.combine(*history, h, k, u, r, v, c, w)["663C"]
    t = w["t"]
    date = 0.50 * t + 0.30 * m["t"] + 0.20 * d["t"]
    free = np.isnan(prior)
    good = (
        ok & m["valid"] & w["valid"] & np.isnan(prev) & np.isnan(old) & np.isnan(b641)
    )
    window = (
        (date > 0)
        & (date <= 8)
        & (t > 0.2)
        & (d["t"] > 0)
        & (k["minT"] > 0)
        & (u["minT"] > 0)
    )
    residual = c[:, color660.FIELDS.index("hybrid_end")]
    checks = {
        "margen_7_8": (t < 7.8) & (d["t"] < 7.85),
        "cruce_en_ventana": (k["maxT"] < 8)
        & (u["maxT"] < 8)
        & (v["tMax"] < 8)
        & (u["maxPost"] < 0.25)
        & (k["maxPost"] < 0.28)
        & (v["postMax"] < 0.35),
        "acuerdo": (abs(t - d["t"]) < 0.32)
        & (abs(t - u["t"]) < 0.37)
        & (abs(t - j["t"]) < 0.29)
        & (abs(t - k["t"]) < 0.39)
        & (abs(t - h["t"]) < 0.50)
        & (abs(v["t"] - t) < 0.55)
        & (u["peak"] < 0.35)
        & (k["peak"] < 0.38),
        "anteriores": (d["score"] > 0)
        & (m["score"] > 0.4)
        & (j["score"] > 0.4)
        & (u["score"] > 0.3)
        & (k["score"] > 0)
        & (d["mixed"] < -0.7),
        "tejido": v["tissueMin"] > 6,
        "recuperacion": (v["relative"] > 0)
        & (v["relativeMin"] > 0)
        & (v["full"] > 0)
        & (v["onsetPeak"] < 0.24),
        "contraste": (w["score"] > 0)
        & (w["rival"] > 0)
        & (w["vote"] > 0)
        & (0.55 * w["score"] + 0.25 * w["hard"] + 0.2 * w["rival"] > 2),
        "direccion": r[:, FIELDS.index("orthExcess")] < 0.08,
        "residuo": residual < 0.02,
    }
    initial = free & good & window
    complete = initial & np.logical_and.reduce(list(checks.values()))
    np.testing.assert_array_equal(complete, free & np.isfinite(frozen))
    np.testing.assert_allclose(date[complete], frozen[complete], atol=1e-7)
    data = rows(bank)
    general = np.array([r["origen"] == "general" for r in data])
    truth = np.array([r["verdad"] or 0 for r in data])
    pending = np.array([r["caso"] == "pendiente" for r in data])
    arrivals = truth > 0
    groups = {
        "hasta_6_excluido": arrivals & (truth < 6),
        "6_a_8": truth >= 6,
        "7_5_a_8": truth >= 7.5,
        "control": ~arrivals & ~pending,
        "pendiente": pending,
    }
    gates = {
        "antes_de_rescate": free,
        "entrada_y_historial": free & good,
        "fecha_posible": initial,
    }
    current = initial.copy()
    for name, mask in checks.items():
        current &= mask
        gates[name] = current.copy()
    result = []
    for group, membership in groups.items():
        q = general & membership
        for name, mask in gates.items():
            alone = None
            if name in checks:
                other = np.logical_and.reduce(
                    [check for key, check in checks.items() if key != name]
                )
                alone = int((q & initial & other & ~checks[name]).sum())
            result.append((group, name, int(q.sum()), int((q & mask).sum()), alone))
    # Auditar el último filtro con el color de referencia solo después de
    # reproducir las decisiones a ciegas. Nunca proporcionar metas al lector.
    from objetivo608 import family
    from optica659 import generator

    last = []
    for i in np.flatnonzero(general & gates["direccion"]):
        seed = data[i]["grupo"]
        index = int(data[i]["id"].split(".")[1])
        key, shift = generator(seed)
        scenes, ideal = family(key, seed, shift)
        case, actual, phase = scenes[index][:3]
        if case != data[i]["caso"] or actual != truth[i]:
            raise ValueError("Desalineación de referencia")
        projected = color660.profile(ideal[index : index + 1].mean(2))[
            0, color660.PROFILE.index("end")
        ]
        last.append(
            {
                "serie": bank,
                "id": data[i]["id"],
                "caso": case,
                "verdad": actual or None,
                "aceptado": int(complete[i]),
                "fechaPropuesta": date[i],
                "errorAbsolutoSiSeAceptara": abs(date[i] - actual) if actual else None,
                "residuoEstimado": residual[i],
                "residuoIdeal": projected,
                "fraccionFinalSimulada": np.mean(phase[88:])
                if case in ("mixta", "llega", "detenida")
                else None,
            }
        )
    return result, last


def main():
    if not (WORK / "Adopcion665.json").is_file():
        raise ValueError("Se requiere el cierre de 665")
    keys = [p + c for p in (*EXAM, *CONFIRM) for c in CAMERAS]
    with ProcessPoolExecutor(int(os.getenv("CAPILAR_PROCESOS", "4"))) as pool:
        tables, last = zip(*pool.map(inspect, keys), strict=True)
    events = [r for block in last for r in block]
    with (WORK / "Residuo665.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(events[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(events)
    with (WORK / "Perdidas665.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["general", "filtro", "total", "quedan", "solo_este_filtro"])
        for parts in zip(*tables, strict=True):
            group, name, n, keep, extra = zip(*parts, strict=True)
            if len(set(group)) != 1 or len(set(name)) != 1:
                raise ValueError("Orden de los contrastes")
            out.writerow(
                [
                    group[0],
                    name[0],
                    sum(n),
                    sum(keep),
                    sum(extra) if extra[0] is not None else None,
                ]
            )


if __name__ == "__main__":
    main()
