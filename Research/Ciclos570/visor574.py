"""Visor autónomo de pares simulados. Sin dependencias de red."""

import json

from evaluar574 import HERE, criteria, np, read


def get(name, group, case):
    rows, x, z = read(name)
    i = next(
        i
        for i, r in enumerate(rows)
        if r["grupo"] == group
        and r["caso"] == "llega"
        and r.get("luz", False) == (name == "luz")
    )
    j = next(
        j
        for j, r in enumerate(rows)
        if r["grupo"] == group
        and r["caso"] == case
        and r.get("luz", False) == (name == "luz")
    )
    r = criteria(x, z["inercial"])

    def one(q):
        est = float(r["candidate"][q])
        return {
            "id": rows[q]["id"],
            "truth": rows[q]["verdad"],
            "time": est if np.isfinite(est) else None,
            "why": str(r["reason"][q]),
            "data": np.round(
                np.array(
                    [-x[q, :, 26], np.hypot(*x[q, :, 46:48].T), -x[q, :, 55]]
                ).astype(float),
                5,
            ).tolist(),
        }

    same = np.array_equal(x[i], x[j])
    return {"versions": [one(i), one(j)], "same": same}


def render():
    data = [
        get("replica", 5741452, "giro"),
        get("luz", 12, "compensada"),
        get("nativa", 4, "sombra"),
        get("adversa", 5742007, "detenida"),
    ]
    assert data[1]["same"]
    html = (
        (HERE / "plantilla574.html")
        .read_text()
        .replace("/*DATOS*/[]", json.dumps(data, allow_nan=False, ensure_ascii=False))
    )
    (HERE / "Capilar574.html").write_text(html)


if __name__ == "__main__":
    render()
