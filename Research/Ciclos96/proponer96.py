import sys, json
from pathlib import Path

k = int(sys.argv[1])
p = Path(f"r{k}")
a = json.loads((p / "Pares.json").read_text())
b = json.loads((p / "Color.json").read_text())[str(k)]
print(
    """Gemini Neon, revisor independiente. Sin herramientas, 170 palabras en español. Capilar intenta medir T90 en los primeros 10 s tras inicio de retirada de presión en pulpejo. 38 ventanas, 13 zonas centrales, 114 intermedias, anillo y falange, RGB y seguimiento. El lector solo ve una toma. Entrenamos con referencia del color difuso en luz fija del simulador para reconstruir 38×13 cambios RGB, déficit, estado y reloj. Meta subir la cobertura sin falsos nuevos por video ni perder aciertos <0,5 s o elevar MAE y manteniendo lentos desde 6 s. Comparación con lector anterior en 480 videos nuevos de 48 manos, 192 cruces/288 controles, ciclo""",
    k,
    a["gate"]["failed"],
)
for g in ["all", "slow"]:
    for key in ["base", "event"]:
        print(g, key, [a["global"][g][key][m] for m in ["valid", "hit", "mae", "fp"]])
for x in ["outer", "flat", "net"]:
    row = b[x] if x != "net" else b[str(k)]["errors"]
    print(
        x,
        "error cambio RGB global, activo, cerca al 90%, destello y falsa recuperación cromática",
        [round(row[m], 3) for m in ["all", "active", "near", "glint", "tint"]],
    )
print(
    "Orden correcto recuperación vs detención: corta, larga, larga + destello, larga + falsa recuperación",
    b[str(k)]["order"],
)
print(sys.argv[2])
