"""Panel posterior a la evaluación, autocontenido y sin dependencias de red."""

import json

import numpy as np

from metricas526 import mark, type_error
from rutas526 import HERE

METHODS = ("496", "520R", "526")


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
    geo = r.get("red") or {}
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
        "why": r["reason526"],
        "zone": zones.get("reason"),
        "veto": common.get("reason") if common.get("veto") else None,
        "points": times,
        "weights": weights,
        "optical": optical,
        "delta": delta,
    }


def replication():
    def read(k):
        return json.loads((HERE / (k + ".json")).read_text())

    tests = read("Intervenciones522")
    ctrl = read("Controles523")
    contrast = read("Contraste524")
    state = read("Resultados526")["passed"]

    def f(x):
        return f"{x:.3f}".replace(".", ",")

    def row(title, *data):
        return (
            "<tr><td>"
            + title
            + "</td>"
            + "".join("<td>" + f(a) + "</td>" for a in data)
            + "</tr>"
        )

    first = ""
    for title, k in [
        ("Banda de luz", "banda"),
        ("Parpadeo de color", "parpadeo"),
        ("Intercambio", "intercambio"),
        ("Pérdida de la zona", "sinZona"),
    ]:
        arms = tests[k]["arms"]

        def avg(field):
            return (arms[1][field] + arms[3][field]) / 2

        first += row(title, 100 * avg("before"), 100 * avg("after"), avg("shift"))
    second = ""
    for j, title in enumerate(
        [
            "Aprendido",
            "Permutado",
            "Fijo al centro",
            "Uniforme",
            "Sin señal global",
            "Sin señal local",
        ]
    ):
        second += row(title, ctrl["mae"][j], ctrl["bandMAE"][j], ctrl["bandShift"][j])
    verdict = (
        "Cumple los criterios en esta simulación."
        if state
        else "Se mantiene 496 como referencia experimental."
    )
    return f"""<section>
      <h2>¿Cambia la confianza al degradar una zona?</h2>
      <p>Se alteran los parches de imagen ya extraídos. La tabla muestra el peso medio de las celdas intervenidas en las redes con ponderación aprendida. El desplazamiento es el cambio absoluto del reloj interno.</p>
      <table><thead><tr><th>Intervención</th><th>Antes %</th><th>Después %</th><th>Cambio s</th></tr></thead><tbody>{first}</tbody></table>
      <p>Los filtros superiores solo cambian el examen de videos. Las pruebas de sensibilidad muestran el banco completo.</p>
    </section>
    <section>
      <h2>¿Importa dónde se asigna el peso?</h2>
      <p>Error absoluto medio en {ctrl["nTimed"]} recuperaciones de 7 a 8,5 s, antes y después de añadir una banda de iluminación. La última columna muestra el cambio del reloj en las {ctrl["n"]} señales evaluables. Todas las columnas están en segundos.</p>
      <table><thead><tr><th>Señales y pesos</th><th>Original</th><th>Con banda</th><th>Cambio</th></tr></thead><tbody>{second}</tbody></table>
      <p>Al rotar la malla 90°, el reloj cambió {f(ctrl["rotationClockShift"])} s en promedio. Son intervenciones sobre redes ya entrenadas. Los tiempos internos se usan para investigación.</p>
      <p>Con todas las variantes de 525, el error interno medio fue {f(contrast["timing"]["mean"][2])} s frente a {f(contrast["timing"]["mean"][1])} s de 517. Una mejor estimación interna por sí sola no autoriza a emitir una respuesta. {verdict}</p>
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
        (HERE / "plantilla526.html")
        .read_text()
        .replace("__REPLICA__", replication())
        .replace("__DATA__", script.replace("<", "\\u003c"))
    )


def main():
    with (HERE / "Evaluacion526.jsonl").open() as f:
        rows = list(map(json.loads, f))
    curves = reference_curves(HERE / "Zonas526.npz")
    results = json.loads((HERE / "Resultados526.json").read_text())
    (HERE / "Capilar526.html").write_text(render(rows, curves, results))


if __name__ == "__main__":
    main()
