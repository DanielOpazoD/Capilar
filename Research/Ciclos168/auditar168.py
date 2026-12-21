"""Auditoría autocontenida de imagen, calibración, trayectoria y riesgo temporal."""

import csv, math
from pares168 import load, TARGET
from verificar173 import read, methods, stats, score


def run():
    if not __debug__:
        raise RuntimeError("Activar las aserciones")
    pairs = load("Codec.json")
    assert len(pairs) == 96
    rows = load("Lecturasrgb0.json")
    movements = read("LecturasEstres.json")
    rgb = {r["key"]: r for r in rows}
    mov = {r["key"]: r for r in movements}
    assert len(rgb) == 192 and len(mov) == 768
    keys = [k for pair in pairs for k in pair["keys"]]
    assert set(keys) == set(rgb)
    info = load("Pares.json")
    original = [mov[k] for k in keys]
    for j, p in enumerate(pairs):
        assert p["seed"] == 8300001 + j and p["slot"] == 2 * (j % 4)
        for z, k in enumerate(p["keys"]):
            assert rgb[k]["seed"] == p["seed"] and rgb[k]["slot"] == p["slot"] + z
            assert p["variants"]["rgb0"]["details"][z]["rgbMAE"] == 0
            assert all(
                rgb[k][field] == mov[k][field]
                for field in ("start", "T", "camera", "glove", "seed", "slot")
            )
    for label, arr, k in [
        ("movMov", original, "event"),
        ("movRGB", original, "swapped"),
        ("rgbMov", rows, "swapped"),
        ("rgbRGB", rows, "event"),
    ]:
        assert stats(arr, k) == info["all"][label]
    table = list(csv.reader((TARGET / "Lecturasrgb0.csv").open()))[1:]
    for r, d, line in zip(rows, load("Confirmacionrgb0.json"), table, strict=True):
        assert d == dict(key=r["key"], confirmed=bool(r["event"]))
        assert r["key"] == line[1] and not score(r, r["event"])["future"]
        for j, m in enumerate(methods):
            assert line[6 + j] == ("" if not r[m] else str(r[m]["t90"]))
    traces = load("Trazas.json")
    assert set(traces) == set(mov)
    common = 0
    for k, s in traces.items():
        assert len(s["reference"]) == 38 and all(map(math.isfinite, s["reference"]))
        for name, ref in (("mov", mov), ("rgb", rgb)):
            v = s[name]
            assert bool(v) == (k in ref and ref[k]["idx"] is not None)
            if not v:
                continue
            assert abs(v["delta"] - (ref[k]["onset"] - ref[k]["start"])) < 1e-7
            for feature in ["level", "now", "sd", "tail"]:
                assert len(v[feature]) == 38 and all(map(math.isfinite, v[feature]))
        common += int(bool(s["mov"]) and bool(s["rgb"]))
    assert common == info["common"]
    reg = load("Regresion.json")
    assert {q["seed"] for q in reg["twins"]} == {8000074, 8000076}
    assert all(
        max(v["contrast"]["maxDifference"].values()) < 0.001 for v in reg["twins"]
    )
    print(
        "768 escenarios y 192 entradas RGB auditadas", common, "con seguimiento común"
    )


if __name__ == "__main__":
    run()
