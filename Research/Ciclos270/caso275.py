"""Confirmar la lectura del control y su pareja para cada intervención."""

from codificacion275 import generate, read, root
import sys

dest = root / "Caso275.json"


def verify():
    data = read(dest)
    trial = read(root / "lecturas/Lestres.json")
    selected = [r for r in trial if r["seed"] == 20300060]
    assert len(selected) == 8 and len(data) == len({v["sha"] for v in data}) == 12
    for r in selected:
        if r["slot"] not in [0, 1, 4, 5]:
            assert r["274"] is None
            continue
        rows = [v for v in data if v["key"] == r["key"]]
        assert [v["crf"] for v in rows] == [14, 23, 27]
        assert all(v["slot"] == r["slot"] for v in rows)
        for m in ["244", "256", "262", "264", "268", "274"]:
            v = rows[1]["reading"].get(m)
            assert bool(v) == bool(r[m])
            if v:
                assert abs(r[m]["t90"] - v["t90"]) < 0.001
        print(
            r["slot"],
            r["T"],
            [
                (
                    v["crf"],
                    v["reading"]["via"],
                    v["reading"]["274"]["t90"] if v["reading"].get("274") else None,
                )
                for v in rows
            ],
        )
    case = read(root / "Curvas.json")[302]
    assert case["hand"] == 20300060 and case["limit"] < 90
    assert case["a"]["key"] == next(r["key"] for r in selected if r["slot"] == 4)
    assert case["b"]["key"] == next(r["key"] for r in selected if r["slot"] == 5)
    assert case["a"]["t"][2] and case["b"]["t"][2]


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate(275, dest)
    verify()
