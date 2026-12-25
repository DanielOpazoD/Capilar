"""Control de las manos, integridad del entrenamiento y métricas tras abrir el examen."""

from hashlib import sha256
import json
import numpy as np
from rutas532 import HERE
from sellar532 import verify
from politica532 import choice


def main():
    verify()
    load = lambda name: json.loads((HERE / name).read_text())
    m = load("nube/matrices.json")
    groups = list(map(set, m["seeds"].values()))
    for name in ("Ajuste532", "Examen532"):
        f = np.load(HERE / (name + ".npz"))
        rows = json.loads(str(f["meta"]))
        groups.append({r["seed"] for r in rows})
        assert f["x"].shape == (len(rows), 19, 44) and np.isfinite(f["x"]).all()
        for i in range(0, len(rows), 9):
            a = rows[i : i + 9]
            assert len({(v["pre"], v["available"], v["seed"]) for v in a}) == 1
            assert [v["case"] for v in a] == ["llega"] * 3 + ["detenida"] * 3 + [
                "nula"
            ] * 3
            assert [v["crf"] for v in a] == [0, 18, 28] * 3
    assert (
        list(map(len, groups)) == [144, 24, 48, 72] and len(set.union(*groups)) == 264
    )
    assert groups[1] <= groups[2] and not groups[0] & groups[2]
    assert not groups[-1] & set.union(*groups[:-1])
    cloud = load("nube/Nube.json")
    assert cloud["verified"] and cloud["sources"]["input"] == m["input"]
    for key, path in [("program", "nube/entrenar531.py"), ("model", "train531.py")]:
        assert cloud["sources"][key] == sha256((HERE / path).read_bytes()).hexdigest()
    for i in range(16):
        card = load(f"nube/pesos/color{i}.json")
        assert (
            all(card[k] == v for k, v in cloud["sources"].items())
            and card["steps"] == 1400
        )
    rows = load("Evaluacion532.json")
    for r in rows:
        v = choice(r["features"], r["forest"], None)
        assert (v["primary"] is None) == (r["primary"] is None) and v["backup"] is None
        for k in ["primary", "backup"]:
            if r[k] != None:
                assert r["T"] and r["T"] <= r["available"] and abs(r[k] - r["T"]) < 0.5
    assert {p["index"] for p in load("Paridad532.json")} == {
        i for i, r in enumerate(rows) if r["primary"] or r["backup"]
    }
    print("Particiones, pesos, paridad y controles verificados")


if __name__ == "__main__":
    main()
