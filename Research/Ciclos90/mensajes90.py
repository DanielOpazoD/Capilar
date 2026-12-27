"""Solo estadísticas agregadas de simulaciones para la revisión externa."""

import json, sys
from pathlib import Path

k = int(sys.argv[1])
p = Path("r%d" % k)
a = json.loads((p / "Pares.json").read_text())
print(
    "Asesoría para Capilar, sin usar herramientas, 150 palabras en español. Objetivo T90 color en pulpejo tras retirada, solo 10 s de observación, más cobertura y aciertos con error <0,5 s sin falsos nuevos ni deterioro de MAE y proporción correctas, incluido >=6 s. Las parejas con y sin rebote comparten fecha. Controles incluyen detención justo antes de 90%, nulos, cambios de luz, destellos y actividad. Tenemos 6 GPU L4, 1905 perfiles de entrenamiento (2671 desde el 93), 480 verificación, unas 960 de calibración. 38 ventanas de 250ms con 96 rasgos ópticos, 150 parches de color y calidad, y del lector anterior, déficit estimado, fase, relojes, RGB centro, falange y anillo. También disponemos RGB de 13 parches. Comparamos el último ciclo",
    k,
    "con el mejor anterior en 48 manos independientes. Resultado de admisión",
    a["pass"],
    "Fallos",
    a["gate"]["failed"],
)
for group in ["all", "slow", "fast"]:
    for mode in ["base", "event"]:
        b = a["global"][group][mode]
        print(
            group,
            mode,
            "cruces, cifras, aciertos, MAE y falsos:",
            [b[j] for j in ["crossings", "valid", "hit", "mae", "fp"]],
        )
print(
    "Nuevos falsos",
    len(a["newFPs"]),
    "frente a anterior,",
    len(a["newFPsAnchor"]),
    "frente a 85. Pares lentos acertados antes y después",
    [a["global"]["paired"]["slow"][j]["bothHit"] for j in ["base", "event"]],
)
print(sys.argv[2])
