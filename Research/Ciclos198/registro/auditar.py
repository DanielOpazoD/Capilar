"""Revisar la consistencia de las tablas publicadas, sin MP4 ni bibliotecas externas."""

import json
from math import isclose
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def main():
    assert __debug__
    p = read("Contraste.json")
    q = read("Prefijos.json")
    m = read("Geometria.json")
    count = len(p["cases"])
    assert (
        count == p["videos"] == 96
        and len({v["seed"] for v in p["cases"]}) == p["hands"] == 12
    )
    assert (
        len({v["sha"] for v in p["cases"]})
        == len({v["key"] for v in p["cases"]})
        == count
    )
    valid = [v for v in p["cases"] if v["reason"] == "ok"]
    assert len(valid) == p["counts"]["ok"]
    assert all(0 <= v["confirmation"] < 0.625 for v in valid)
    for name, values in {
        "ms": [r["ms"] for r in valid],
        "latency": [r["confirmation"] for r in valid],
        "errorStart": [abs(r["origin"] - r["start"]) for r in valid],
        "endDifference": [r["endDifference"] for r in valid],
    }.items():
        assert isclose(median(values), p[name]["median"]) and isclose(
            max(values), p[name]["max"]
        )
    for axis, methods in p["comparison"].items():
        for k, v in methods.items():
            assert (
                sum(
                    v[name]
                    for name in ("missing", "originsDiffer", "noWindow", "comparable")
                )
                == v["pairs"]
                == 48
            )
            if k == "causal":
                assert v["differentBeforePixels"] == 0
        print(
            axis,
            "parejas comparables",
            methods["causal"]["comparable"],
            "anticipaciones",
            methods["original"]["differentBeforePixels"],
            "→",
            methods["causal"]["differentBeforePixels"],
        )
    assert {r["intervention"] for r in q} == {"light", "camera", "green"}
    assert all(r["cuts"] == 38 and r["controls"] == 37 and r["maximum"] == 0 for r in q)
    assert m["pairs"] == len(m["cases"])
    assert m["anchorBetterTail"] == sum(
        r["centers"]["tail"] < r["dragged"]["tail"] for r in m["cases"]
    )
    for a in ("centers", "dragged"):
        for b, value in m[a].items():
            assert isclose(median(r[a][b] for r in m["cases"]), value)
    print("Tomas válidas", len(valid), "cortes comprobados", sum(r["cuts"] for r in q))


if __name__ == "__main__":
    main()
