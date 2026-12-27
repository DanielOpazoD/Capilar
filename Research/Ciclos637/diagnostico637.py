"""Diagnóstico retrospectivo de 636. No entrena, modifica ni selecciona lectores.

Los únicos bancos permitidos son d630 y las dos réplicas históricas j636 y k636.
La etiqueta se usa después de predecir, incluso en la comparación por parejas.
"""

import json
from pathlib import Path

import decision633
import decision636
import fusion625
import fusion632
import numpy as np
from evaluar612 import verify

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos630"
SOURCES = (("j636", "k636"), ("d630",))
LIGHTS = ("base", "tono", "deriva")
finite = np.isfinite


def load(splits, light):
    if splits not in SOURCES or light not in LIGHTS:
        raise ValueError("Solo se admiten las series históricas de este diagnóstico")
    banks = [s + light for s in splits]
    rows = [r for k in banks for r in json.loads((ROOT / f"{k}.json").read_bytes())]

    def arrays(name):
        parts = []
        for k in banks:
            with np.load(ROOT / f"{k}_{name}.npz", allow_pickle=False) as data:
                parts.append(dict(data))
        return {key: np.concatenate([d[key] for d in parts]) for key in parts[0]}

    a, f, g = (arrays(k) for k in ("ref625", "625", "631"))
    choices = decision633.candidates(a, f, g)
    readings = decision636.consensus(choices)
    before, after = readings["629"], readings["636"]
    expected = np.concatenate([np.load(ROOT / f"{k}_629.npy") for k in banks])
    np.testing.assert_allclose(before, expected, atol=2e-6, rtol=0)
    for pred in (before, after):
        verify(rows, pred)
    # Reloj interno de 633 inmediatamente antes de decidir y antes del límite
    # de salida. Una buena fecha no demuestra que haya habido un cruce.
    t, h, u, valid = fusion632.compute(a, f, g)
    d, score = fusion625.estimate(a, f)
    prev, small = choices["630T"], choices["630S"]
    anchor = np.where(finite(prev), prev, np.where(finite(small), small, d))
    weight = np.clip(0.8 - 0.5 * g["dt"] - 0.3 * abs(t - g["t"]), 0.30, 0.8)
    clock = anchor + weight * (t - anchor)
    valid &= finite(clock) & finite(h) & finite(u) & finite(score) & finite(d)
    keep = finite(after)
    emitted = np.where((clock > 0) & (clock <= 8), clock, before)
    np.testing.assert_allclose(emitted[keep], after[keep], atol=1e-8, rtol=0)
    if (keep & ~valid).any():
        raise ValueError("Una lectura no tiene soporte")
    return {
        "rows": rows,
        "a": a,
        "f": f,
        "g": g,
        "ref": arrays("ref"),
        "before": before,
        "after": after,
        "clock": clock,
        "valid": valid,
        "t": t,
        "h": h,
        "u": u,
        "d": d,
        "score": score,
    }


def gates(ref, a, valid):
    # Reconstrucción de las condiciones de 598 desde confianza601.passive
    # y extraer602.original. Si falla la equivalencia se detiene el diagnóstico.
    x = ref["f"]
    poor = (
        ~ref["valid"] | (x[:, 28] <= 0.18) | (x[:, 14] <= np.log(5)) | (x[:, 26] <= 0)
    )
    net = (ref["net"] <= 0) | (ref["net"] > 8)
    margin = x[:, 12] <= 0
    spread = ref["err"] >= 0.45
    # El signo del ajuste físico no siempre se puede recuperar de la columna
    # truncada a ±2. Se conserva una categoría para el resto de la puerta.
    early = poor | net | margin | spread
    if (early & ref["base"]).any():
        raise ValueError("La descomposición de 598 no reproduce sus condiciones")
    np.testing.assert_array_equal(a["v"], ref["base"] & (a["t"] > 0) & (a["t"] <= 8))
    return (poor, net, margin, spread, ~ref["base"], ~a["v"], ~valid)


def paired_score(x, i, j):
    return f"{100 * ((x[i] > x[j]).mean() + 0.5 * (x[i] == x[j]).mean()):.1f}"


def describe(
    out, light, rows, a, f, g, ref, before, after, clock, valid, t, h, u, d, score
):
    y = np.array([r["verdad"] or 0.0 for r in rows])
    kind = np.array([r["caso"] for r in rows])
    src = np.array([r["origen"] for r in rows])
    family = np.array([r["grupo"] for r in rows])
    pos, limit, general = y > 0, y >= 7.5, src == "general"
    old, new = finite(before), finite(after)
    good = abs(clock - y) < 0.5
    tests = gates(ref, a, valid)
    for group, mask in (
        ("total", pos),
        ("límite", limit),
        ("general", pos & general),
        ("general límite", limit & general),
    ):
        miss = mask & ~new
        usable = miss & valid
        out["cifras"].append(
            (
                light,
                group,
                mask.sum(),
                (mask & old).sum(),
                (mask & new).sum(),
                (mask & ~old & new).sum(),
                (miss & old).sum(),
                (mask & (abs(before - y) < 0.5)).sum(),
                (mask & (abs(after - y) < 0.5)).sum(),
            )
        )
        if group.startswith("general"):
            q = miss.copy()
            causes = []
            for excluded in tests:
                causes.append((q & excluded).sum())
                q &= ~excluded
            np.testing.assert_array_equal(q, usable)
            out["puertas"].append((light, group, miss.sum(), *causes, usable.sum()))
            # Motivos simultáneos de falta de rescate, no una descomposición aditiva.
            risk = (u <= 3) | (score <= 1.9) | (h <= 4.6)
            weak = (f["worst"] <= 1) | (g["worst"] <= 1)
            window = (clock >= 7.85) | (t >= 7.8) | (g["t"] >= 7.85) | (d > 8)
            residual = (
                (a["prior"] <= 0)
                | (a["prior"] >= 0.1)
                | (f["remain"] <= 0)
                | (f["remain"] >= 0.1)
                | (g["maxDef"] >= 0.1)
                | (g["maxRest"] >= 0.1)
            )
            out["rechazos"].append(
                (
                    light,
                    group,
                    usable.sum(),
                    (usable & good).sum(),
                    (usable & good & (clock > 0) & (clock <= 8)).sum(),
                    (miss & (abs(g["t"] - y) < 0.5)).sum(),
                    *(
                        (usable & x).sum()
                        for x in (risk, weak, window, residual, abs(t - g["t"]) >= 0.18)
                    ),
                )
            )
    for i in np.flatnonzero(limit & old & ~new):
        out["retiros"].append(
            (
                light,
                rows[i]["id"],
                src[i],
                *(f"{x[i]:.4f}" for x in (y, before, clock, u, h, f["late"])),
            )
        )
    changes = (abs(before - y) < 0.5) != (abs(after - y) < 0.5)
    for i in np.flatnonzero(limit & old & new & changes):
        out["comunes"].append(
            (
                light,
                rows[i]["id"],
                src[i],
                *(f"{x[i]:.4f}" for x in (y, before, after, g["t"], t)),
                "pierde" if abs(before[i] - y[i]) < 0.5 else "gana",
            )
        )
    for source in ("general", "otrasLuces", "copias"):

        def indices(label, source=source):
            ix = np.flatnonzero((src == source) & (kind == label))
            return ix[np.argsort(family[ix])]

        left, right = indices("llega"), indices("mixta")
        np.testing.assert_array_equal(family[left], family[right])
        if len(np.unique(family[left])) != len(left):
            raise ValueError("Una familia aporta varias parejas")
        both = valid[left] & valid[right]
        i, j = left[both], right[both]
        wrong = new[right]
        out["parejas"].append(
            (
                light,
                source,
                len(left),
                (new[left] & wrong).sum(),
                (~new[left] & wrong).sum(),
                (wrong & (abs(after[right] - y[left]) < 0.5)).sum(),
                len(i),
                f"{1000 * np.median(abs(clock[i] - clock[j])):.1f}",
                *(
                    paired_score(x, i, j)
                    for x in (-abs(g["t"] - f["t"]), -g["rest"], -g["mixed"], h)
                ),
            )
        )
    for label in ("llega", "mixta", "pendiente"):
        subset = general & (kind == label)
        out["soporte"].append(
            (
                light,
                label,
                subset.sum(),
                (subset & ~ref["valid"]).sum(),
                (subset & ~ref["base"]).sum(),
                (subset & ~a["v"]).sum(),
                (subset & ~valid).sum(),
            )
        )
    for group, mask in (
        ("mixta", kind == "mixta"),
        ("pendiente", kind == "pendiente"),
        ("otros", ~pos & ~np.isin(kind, ("mixta", "pendiente"))),
    ):
        out["alarmas"].append(
            (
                light,
                group,
                mask.sum(),
                (mask & old).sum(),
                (mask & new).sum(),
                (mask & new & ~old).sum(),
                (mask & ~new & old).sum(),
            )
        )
    return [(r["id"], r["grupo"], r["caso"], r["verdad"], r["origen"]) for r in rows]


HEADERS = {
    "cifras": "Cámara|Grupo|N|629|636|Ganadas|Retiradas|Aciertos 629|Aciertos 636",
    "puertas": "Cámara|Grupo|Sin cifra|Calidad|Red|Margen|Dispersión|Otro 598|607|Posterior|Válidas",
    "rechazos": "Cámara|Grupo|Válidas|Reloj acertado|En ventana y acertado|631 en todas|Riesgo|Débil|Límite|Residuo|Desacuerdo",
    "retiros": "Cámara|Caso|Origen|T90|629|Reloj|Margen 630|Margen 632|Tardío 625",
    "comunes": "Cámara|Caso|Origen|T90|629|636|631|632|Acierto",
    "soporte": "Cámara|Clase general|N|Sin señal|Excluidos hasta 598|Hasta 607|Hasta 632",
    "parejas": "Cámara|Origen|N|Ambas|Solo mixta|Mixta cerca|Pares válidos|Δ ms|Acuerdo %|Residuo %|Mixta %|632 %",
    "alarmas": "Cámara|Clase|N|629|636|Nuevas|Evitadas",
}


def main():
    for splits in SOURCES:
        print("##", " y ".join(splits), flush=True)
        out = {k: [] for k in HEADERS}
        identity = None
        for light in LIGHTS:
            current = describe(out, light, **load(splits, light))
            if identity is not None and identity != current:
                raise ValueError("Las referencias cambiaron entre exposiciones")
            identity = current
        for name, table in out.items():
            header = HEADERS[name].split("|")
            print(f"\n### {name.capitalize()}\n")
            for line in [header, ["---"] * len(header), *table]:
                print("|", " | ".join(map(str, line)), "|")
        print()


if __name__ == "__main__":
    main()
