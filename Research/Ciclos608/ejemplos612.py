"""Ejemplos descriptivos elegidos tras el examen. No estiman frecuencias."""

import json

import numpy as np

from generar612 import WORK


def show(work=WORK):
    examples = []

    def collection(name):
        rows = json.loads((work / f"{name}.json").read_text())
        with np.load(work / f"{name}_607.npz") as f:
            b = f["d"]
        d = np.load(work / f"{name}_612.npy")
        with np.load(work / f"{name}_trazas.npz") as f:
            x = dict(f)

        def add(title, condition):
            ids = np.flatnonzero(condition)
            if not len(ids):
                return None
            gap = np.abs(x["observado"][ids] - x["ideal"][ids]).mean(1)
            index = ids[np.argsort(gap)[len(ids) // 2]]

            def seconds(v):
                return float(v) if np.isfinite(v) else None

            row = rows[index]
            item = {k: row[k] for k in ("id", "caso", "verdad")}
            item.update(
                nombre=title,
                serie=name,
                base=seconds(b[index]),
                actual=seconds(d[index]),
            )
            for k, v in x.items():
                item[k] = v[index].astype(float).round(6).tolist()
            examples.append(item)
            return index

        y = np.array([r["verdad"] or 0.0 for r in rows])
        return (
            add,
            np.array([r["caso"] for r in rows]),
            y,
            np.isfinite(b),
            np.isfinite(d),
        )

    add, k, y, b, d = collection("luces612")
    add("01 · Toma recuperada", (y > 0) & ~b & d)
    add, k, y, b, d = collection("principal612")
    add("02 · Alarma evitada", (k == "mixta") & b & ~d)
    add("03 · Alarma persistente", (k == "mixta") & b & d)
    add("04 · Relleno lento", (y >= 7.5) & b & d)
    add("05 · Abstención nueva", (y > 0) & b & ~d)
    add("06 · Sombra aislada", (k == "sombra") & ~d)
    add, k, y, b, d = collection("copias612")
    i = add("07 · Tejido del par", (y > 0) & d)
    if i is not None:
        add("08 · Copia del mismo par", np.arange(len(y)) == i + 3)
        for key in ("observado", "plano", "red", "actual"):
            np.testing.assert_allclose(
                examples[-1][key], examples[-2][key], atol=0.0001
            )
    examples[0], examples[1] = examples[1], examples[0]
    for j, item in enumerate(examples, 1):
        item["nombre"] = f"{j:02d} · " + item["nombre"].split(" · ", 1)[1]
    (work / "Ejemplos612.json").write_text(
        json.dumps(examples, ensure_ascii=False, allow_nan=False, indent=1) + "\n"
    )
    for ex in examples:
        print(ex["nombre"], ex["caso"], ex["verdad"], ex["base"], ex["actual"])


if __name__ == "__main__":
    show()
