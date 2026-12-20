"""Comprobación autocontenida de la comparación de compresión."""

import json, math, csv
from verificar167 import ROOT, methods, stats, score, read


def load(name):
    return json.loads((ROOT / "r162" / name).read_text())


def verify():
    if not __debug__:
        raise RuntimeError("Activar las aserciones")
    pairs = load("Codec.json")
    a = load("Pares.json")
    keys = [k for entry in pairs for k in entry["keys"]]
    assert len(set(keys)) == len(keys) == 192
    rows = load("Lecturasrgb0.json")
    by = {r["key"]: r for r in rows}
    old = {r["key"]: r for r in read("LecturasEstres.json")}
    decisions = load("Confirmacionrgb0.json")
    assert len(rows) == len(decisions) == len(by) == 192
    common = set()
    for j, item in enumerate(pairs):
        assert item["seed"] == 8000001 + j and item["slot"] == 2 * (j % 4)
        for z, k in enumerate(item["keys"]):
            row = by[k]
            assert row["slot"] == item["slot"] + z and row["seed"] == item["seed"]
            assert item["variants"]["rgb0"]["details"][z]["rgbMAE"] == 0
            assert all(
                row[q] == old[k][q]
                for q in ("T", "start", "slot", "seed", "glove", "camera")
            )
            if row["idx"] is not None and old[k]["idx"] is not None:
                common.add(k)
    table = list(csv.reader((ROOT / "r162/Lecturasrgb0.csv").open()))[1:]
    for r, d, line in zip(rows, decisions, table, strict=True):
        assert d == dict(key=r["key"], confirmed=bool(r["event"]))
        assert line[1] == r["key"] and not score(r, r["event"])["future"]
        assert not r["event"] or r["diagnostic"]["anatomy"]["accepted"]
        for j, m in enumerate(methods):
            assert line[6 + j] == (str(r[m]["t90"]) if r[m] else "")
    for label, data in (("crf27", old), ("rgb0", by)):
        records = [data[k] for k in keys]
        assert a["all"][label] == {m: stats(records, m) for m in methods}
    for name in ("hit", "valid", "fp"):
        assert (
            a["effects"][name]["delta"]
            == a["all"]["rgb0"]["event"][name] - a["all"]["crf27"]["event"][name]
        )
    traces = load("Trazas.json")
    assert common == set(traces) and a["common"] == len(traces)
    for channels in traces.values():
        assert all(
            len(v) == 38 and all(map(math.isfinite, v)) for v in channels.values()
        )
        assert all(0 <= q <= 1 for n in ["gain", "gainRGB"] for q in channels[n])
    assert a["restoration"]["rgb0"]["bypass"]["mae"] == 0
    print(len(traces), "trazas comunes de 192 verificadas")


if __name__ == "__main__":
    verify()
