"""Informe con todas las series, comparación por tramo y errores añadidos y evitados."""

import json

from datos602 import HERE


def render():
    doc = json.loads((HERE / "Resultados607.json").read_bytes())
    # La página contiene únicamente los datos agregados.
    content = json.dumps(
        doc, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )
    template = (HERE / "panel607.html.in").read_text()
    assert template.count("/*RESULTADOS*/") == 1
    (HERE / "Capilar607.html").write_text(template.replace("/*RESULTADOS*/", content))


if __name__ == "__main__":
    render()
