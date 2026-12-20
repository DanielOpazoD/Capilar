"""Generar las tablas del desenlace secundario sin dependencias de ML."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def data(path):
    return json.loads((ROOT / path).read_text())


def fmt(v, d=2):
    return f"{v:.{d}f}".replace(".", ",") if v is not None else "—"


def generate():
    p = data("r137/Pronostico.json")
    bands = data("r137/Bandas.json")
    calibration = data("r135/Calibracion.json")
    doc = [
        "# ¿Hasta dónde es posible proyectar el color?",
        "El 90 % marca la medición. Los niveles posteriores ayudan a interpretar cómo sigue cambiando el color. El 100 % representa el nivel de reposo del simulador. Una curva puede aproximarse sin cruzar esa línea, pasarla o volver a bajar. El ensayo termina a los 10 segundos.",
    ]
    for key, title in [
        ("137", "Examen general"),
        ("estres", "Luz y movimiento"),
        ("deriva", "Deriva de color"),
    ]:
        r = p[key]
        doc += [
            "## " + title,
            "### Cuántas recuperaciones alcanzan cada nivel",
            "Se usa la trayectoria de referencia a 30 Hz, incluso para tomas sin perfil visual. La tolerancia de cruce es 10⁻¹⁰ de la amplitud. Las medianas sólo se refieren a los casos en que se observó ese nivel antes del límite. Son segundos adicionales desde el T90.",
        ]
        rows = [
            "| Grupo | T90 | Llegan al 95 % | Demora | Llegan al 99 % | Demora | Llegan al 100 % | Demora |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for code, label in [
            ("all", "Todos"),
            ("slow", "6 a <8 s"),
            ("limit", "8 a 10 s"),
        ]:
            levels = r["duration"][code]
            if levels["90"]["total"]:
                cells = [label, str(levels["90"]["total"])]
                for level in ["95", "99", "100"]:
                    v = levels[level]
                    cells.extend([str(v["reached"]), fmt(v["medianLag"])])
                rows.append("| " + " | ".join(cells) + " |")
        doc += [
            "\n".join(rows),
            "### Pronóstico de la recuperación",
            "Error absoluto medio en puntos porcentuales. Se promedia primero dentro de cada video, luego dentro de cada mano y finalmente entre manos. La columna «frente a mantener» es el intervalo descriptivo del 95 % de la diferencia de error con 2.000 remuestreos de manos. Un intervalo completamente negativo favorece a la red. El ancho y la cobertura corresponden a la banda nominal del 80 %.",
        ]
        rows = [
            "| Origen y destino | Horizonte | Manos | Videos | Red | Mantener | Exponencial | Frente a mantener | Ancho | Dentro |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for code, label in [
            ("fixedAll", "5,75 s · todos con blanqueamiento"),
            ("fixedSlow", "5,75 s · T90 de 6 a <8 s"),
            ("fixedControl", "5,75 s · controles con blanqueamiento"),
            ("beforeIntoTail", "Antes del T90 hacia 90–100 %"),
            ("slowBeforeIntoTail", "Igual, con T90 de 6 a <8 s"),
            ("afterIntoTail", "Tras el T90 hacia 90–100 %"),
            ("slowAfterIntoTail", "Igual, con T90 de 6 a <8 s"),
            ("beforeStillActive", "Antes del T90 hacia <90 %"),
            ("overshoot", "Destino sobre 100 %"),
            ("control", "Controles con blanqueamiento"),
        ]:
            for horizon, values in r["results"].items():
                v = values[code]
                if not v["hands"]:
                    continue
                row = (
                    [
                        label,
                        horizon.replace(".", ",") + " s",
                        str(v["hands"]),
                        str(v["clips"]),
                    ]
                    + [fmt(v[j] * 100) for j in ["mae", "persistence", "logarithmic"]]
                    + [
                        " a ".join(fmt(100 * x) for x in v["vsPersistence"]),
                        fmt(100 * v["width"]),
                        fmt(100 * v["covered"], 1) + " %",
                    ]
                )
                rows.append("| " + " | ".join(row) + " |")
        doc += [
            "\n".join(rows),
            "### Con qué frecuencia se cumple la probabilidad prevista",
            "Corte común centrado en 5,75 s y horizonte de un segundo. Proporción del grupo en ese nivel o por encima en el instante objetivo y probabilidad media prevista. El error de Brier es el promedio del error cuadrático de probabilidad. Un valor menor es mejor. Se excluyen tomas sin blanqueamiento o sin perfil.",
        ]
        rows = [
            "| Grupo | Nivel | Observado | Pronóstico | Brier de la red | Brier al mantener |",
            "|---|---:|---:|---:|---:|---:|",
        ]
        for code, label in [
            ("fixedAll", "Todos"),
            ("fixedSlow", "6 a <8 s"),
            ("fixedControl", "Controles"),
        ]:
            for level, v in r["results"]["1.0"][code]["thresholds"].items():
                rows.append(
                    "| "
                    + " | ".join(
                        [
                            label,
                            level + " %",
                            fmt(100 * v["rate"], 1) + " %",
                            fmt(100 * v["predicted"], 1) + " %",
                            fmt(v["brier"], 4),
                            fmt(v["persistence"], 4),
                        ]
                    )
                    + " |"
                )
        b = bands[key]["all"]
        doc += [
            "\n".join(rows),
            "### Banda conjunta por mano",
            f"Con los tres horizontes y todas las variantes de una mano, la banda sin ajuste cubrió {b['raw']}/{b['n']} manos completas. Tras ampliar cada lado en {fmt(100 * calibration[key]['slack'])} puntos usando el banco histórico correspondiente, cubrió {b['adjusted']}/{b['n']}. El ancho medio pasó de {fmt(100 * b['width'])} a {fmt(100 * b['adjustedWidth'])} puntos. Este contraste no cambia la admisión.",
        ]
    doc += [
        "## Cómo interpretar las comparaciones",
        "Las mediciones fijas evalúan un mismo centro de ventana. Los grupos que se definen por el destino real son descriptivos y no se pueden reconocer con certeza de antemano. El nivel al destino y el primer paso por ese nivel son variables distintas. Se conserva el signo del déficit en los rebotes. El modelo usa 125 ms de imágenes posteriores al centro de la ventana. Por tanto, al terminar de observarla, para el horizonte nominal de 1 s quedan 0,875 s hasta el centro de destino. La comprobación por prefijos se refiere a la red sobre el tejido ya seguido. Los resultados son simulados.",
    ]
    return "\n\n".join(doc) + "\n"


if __name__ == "__main__":
    (ROOT / "Pronostico.md").write_text(generate())
