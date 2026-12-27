"""Generar un informe HTML autónomo con métricas y un caso auditable."""

import json

import numpy as np

from banco576 import family
from observacion576 import HERE, WORK


def pair():
    rows = json.loads((WORK / "relieve_y.json").read_text())
    z = np.load(WORK / "relieve_segunda.npz")["c582"]
    candidates = [
        (abs(r["verdad"] - 7), j)
        for j, r in enumerate(rows)
        if r["causa"] == "original" and np.isfinite(z[j]) and np.isfinite(z[j + 4])
    ]
    _, i = min(candidates)
    g = rows[i]["grupo"]
    cases = {name: a for name, *a in family(g)}
    a, b = cases["llega"][1], cases["detenida"][1]
    x = np.load(WORK / "relieve_x.npz")["largo"]
    assert rows[i + 4]["grupo"] == g and rows[i + 4]["causa"] == "aditiva"
    np.testing.assert_array_equal(x[i, :, :40], x[i + 4, :, :40])
    return {
        "id": g,
        "t90": float(rows[i]["verdad"]),
        "a": a.round(6).tolist(),
        "b": b.round(6).tolist(),
        "optical": (1 + x[i, :, 55] / max(0.1, -x[i, 0, 55])).round(6).tolist(),
        "t1": float(z[i]),
        "t2": float(z[i + 4]),
        "tissue": x[i, :, 40].round(6).tolist(),
        "shadow": x[i + 4, :, 40].round(6).tolist(),
    }


def main():
    data = json.loads((HERE / "Resultados582.json").read_text())
    content = {
        k: {
            "n": v["llegadas"],
            "c": v["controles"],
            "p": v["pendientes"],
            "groups": v["familias"],
            "models": {
                m: dict(
                    **v["metodos"][m]["bandas"]["todos"],
                    slow=v["metodos"][m]["bandas"]["6a8"],
                    late=v["metodos"][m]["bandas"]["75a8"],
                    fp=v["metodos"][m]["fp"],
                    nf=v["metodos"][m]["nuevos"],
                    ant=v["metodos"][m]["anticipados"],
                )
                for m in ["c574", "c580", "c582", "inicio582"]
            },
        }
        for k, v in data.items()
        if k in ("replica", "dificil", "giros", "cuadros", "relieve")
    }
    result = (
        (HERE / "visor.html.in")
        .read_text()
        .replace("__DATOS__", json.dumps(content, allow_nan=False))
        .replace("__PAR__", json.dumps(pair(), allow_nan=False))
    )
    (HERE / "Capilar583.html").write_text(result)


if __name__ == "__main__":
    main()
