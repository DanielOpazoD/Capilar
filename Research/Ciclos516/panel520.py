"""Panel posterior a la evaluación, autocontenido y sin dependencias de red."""

import json

import numpy as np

from metricas520 import mark, type_error
from rutas520 import HERE

METHODS = ("496", "514R", "520")


def reference_curves(path):
    """La referencia es un promedio ponderado de 13 zonas a 30 Hz."""
    curves = {}
    with np.load(path, allow_pickle=False) as z:
        weights = z["weights"]
        if weights.shape != (len(z["seed"]), 13) or not np.allclose(weights.sum(1), 1):
            raise ValueError("Pesos de referencia inválidos")
        for case in ("llega", "detenida"):
            global_curve = (z[case] @ weights[:, :, None])[:, :, 0]
            for seed, curve in zip(z["seed"], global_curve, strict=True):
                if len(curve) != 301:
                    raise ValueError("Se esperan 301 cuadros")
                curves[int(seed), case] = (curve * 100).round(5).tolist()
    return curves


def compact(r):
    def entry(k):
        p = r[k]
        return {
            "t": None if not p else p["t"] if p["side"] == -1 else "≥8",
            "ok": bool(mark(r, p)["useful"]),
            "error": type_error(r, k),
        }

    zones = r.get("zones") or {}
    geo = r.get("geo") or {}
    common = r.get("common") or {}
    times = zones.get("times") or [None] * 25
    weights = geo.get("weights") or [None] * 25
    if len(times) != 25 or len(weights) != 25:
        raise ValueError("Se esperan dos mallas de 5 × 5")
    delta = None if r.get("origin") is None else r["origin"] - r["start"]
    optical = [
        [round(delta + tick / 2, 6), round(100 * (1 - deficit), 4)]
        for tick, deficit in enumerate(zones.get("curve") or [], 1)
        if deficit is not None and delta is not None
    ]
    return {
        "hand": r["seed"],
        "set": r["tag"],
        "T": r["T"],
        "case": r["case"],
        "crf": r["crf"],
        "limit": r["limit"],
        "glove": r["glove"],
        "neighbor": r["neighbor"],
        "family": r["family"],
        "out": [entry(k) for k in METHODS],
        "why": r["reason520"],
        "zone": zones.get("reason"),
        "veto": common.get("reason") if common.get("veto") else None,
        "points": times,
        "weights": weights,
        "optical": optical,
        "delta": delta,
    }


def replication():
    review = json.loads((HERE / "Resultados520R.json").read_text())
    items = review["groups"]
    body = ""
    for title, group, val, den in [
        ("Cobertura", "total", "anyPositive", "positive"),
        ("Aciertos útiles", "total", "useful", "positive"),
        ("Aciertos entre 8 y 8,5 s", "objetivo", "useful", "positive"),
        ("Positivos en controles", "total", "controlFP", "control"),
        ("Falsas prolongaciones", "total", "alarma", "eligible"),
        ("Cifras cortas en ≥8 s", "total", "corta", "prolonged"),
    ]:
        cells = [
            f"<td>{items[group][k][val]} / {items[group][k][den]}</td>"
            for k in ("496", "520R")
        ]
        body += "<tr><td>" + title + "</td>" + "".join(cells) + "</tr>"
    state = (
        "Cumple los criterios en esta réplica."
        if review["passed"]
        else "No cumple todos los criterios en esta réplica."
    )
    return f"""<section>
        <h2>¿Qué aportó la malla de 25 celdas?</h2>
        <p>En 118 recuperaciones con ambas estimaciones, el error medio absoluto fue de 0,51 s al combinar curvas y de 0,59 s al tomar la mediana de tiempos. Los pesos aprendidos fueron casi uniformes. La reconstrucción redujo un 10,1 % el error de contraste frente a la versión sin pérdidas.</p>
        <p>El candidato 520 añadió dos aciertos. La regla heredada de 514R también introdujo un positivo en un control y una falsa prolongación. Se conserva 496 como referencia de investigación.</p>
    </section>
    <section>
        <h2>Réplica independiente · 520R</h2>
        <p>La variante 520R conserva 496 y solo admite ampliaciones con respaldo regional. Esta prueba se diseñó después de revisar el primer examen. Comprende otras 24 manos simuladas y 216 archivos. Los filtros anteriores no modifican esta tabla.</p>
        <table><thead><tr><th>Réplica completa</th><th>496</th><th>520R</th></tr></thead><tbody>{body}</tbody></table>
        <p>{state} La simulación sigue pendiente de contraste con grabaciones reales.</p>
    </section>"""


def render(rows, curves, results):
    data = [compact(r) for r in rows]
    for i, k in enumerate(METHODS):
        total = results["groups"]["total"][k]
        outcomes = [row["out"][i] for row in data]
        if (
            sum(o["ok"] for o in outcomes) != total["useful"]
            or sum(o["error"] == "control" for o in outcomes) != total["controlFP"]
        ):
            raise ValueError(f"El resumen de {k} no corresponde al banco")
    data.sort(
        key=lambda r: (
            not any(t is not None for t in r["points"]),
            not (r["out"][2]["ok"] and not r["out"][0]["ok"]),
            abs((r["T"] or 100) - 8),
            r["hand"],
            r["crf"],
        )
    )
    payload = {
        "rows": data,
        "reference": {f"{seed}.{case}": v for (seed, case), v in curves.items()},
        "passed": results["passed"],
    }
    for r in data:
        if r["case"] != "nula" and (r["hand"], r["case"]) not in curves:
            raise ValueError("Falta la referencia programada")
    script = json.dumps(
        payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )
    return (
        (HERE / "plantilla520.html")
        .read_text()
        .replace("__REPLICA__", replication())
        .replace("__DATA__", script.replace("<", "\\u003c"))
    )


def main():
    with (HERE / "Evaluacion520.jsonl").open() as f:
        rows = list(map(json.loads, f))
    curves = reference_curves(HERE / "Zonas520.npz")
    results = json.loads((HERE / "Resultados520.json").read_text())
    (HERE / "Capilar520.html").write_text(render(rows, curves, results))


if __name__ == "__main__":
    main()
