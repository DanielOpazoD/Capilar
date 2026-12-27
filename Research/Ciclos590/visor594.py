"""Informe local. Las curvas son contrastes ópticos observados a partir de cuadros sintéticos."""

import json

import numpy as np

from banco590 import HERE, WORK
from nativo594 import read
from optica590 import observe


def case(name, profile, first, second):
    root = WORK / name / "camara594"
    plan = json.loads((root / "pruebas.json").read_bytes())
    rows = json.loads((HERE / f"Luz594-{name}.json").read_text())["filas"]

    def get(kind):
        row = next(r for r in plan if r["profile"] == profile and r["kind"] == kind)
        raw = (root / row["file"]).read_bytes()
        z, q, p, err = read(json.loads(raw), row["releaseUS"])
        assert err is None
        x = observe(z, q, p)
        u = x[:, 7].astype(float)
        y = np.round(100 * (1 - u / u[0]), 2).tolist()
        r = next(v for v in rows if v["id"] == row["file"])
        return {
            "curve": y,
            "t": r["verdad"],
            "led": r["continua"],
            "frozen": r["union"],
        }, raw

    a, d = get(first)
    b, e = get(second)
    return {"a": a, "b": b, "identical": d == e}


def generate():
    cases = [
        case("segunda", 59427, "llega", "copia"),
        case("mixtas", 59428, "llega", "mixta"),
        case("segunda", 59413, "llega", "neutra"),
    ]
    assert cases[0]["identical"]
    data = json.loads((HERE / "Resultados594.json").read_text())
    data.update(json.loads((HERE / "Replica594.json").read_text()))
    payload = {
        "cases": cases,
        "tables": {
            k: {m: data[k][m] for m in ("base", "union", "geometria")}
            for k in ("nuevo", "adverso", "replica", "cuadros", "externo")
        },
    }
    page = (
        (HERE / "visor.html.in")
        .read_text()
        .replace("__DATA__", json.dumps(payload, ensure_ascii=False, allow_nan=False))
    )
    (HERE / "Capilar594.html").write_text(page)


if __name__ == "__main__":
    generate()
