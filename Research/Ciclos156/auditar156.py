"""Comprobar el emparejamiento, tablas y señales con Python estándar."""

import json, math, csv
from verificar161 import ROOT, stats, methods, score


def load(name):
    return json.loads((ROOT / name).read_text())


def verify():
    if not __debug__:
        raise RuntimeError("Usar Python sin optimizar")
    meta = load("r156/Codec.json")
    keys = [k for pair in meta for k in pair["keys"]]
    comp = load("r158/Resumen.json")
    traces = load("r158/Trazas.json")
    assert len(meta) == 96 and len(keys) == len(set(keys)) == 192
    assert [p["seed"] for p in meta] == list(range(7700001, 7700097))

    def order(name):
        data = {r["key"]: r for r in load(name)}
        return [data[k] for k in keys]

    rows = order("r156/Lecturasrgb0.json")
    old = order("r161/LecturasEstres.json")
    common = set()
    csvrows = list(csv.reader((ROOT / "r156/Lecturasrgb0.csv").open()))[1:]
    assert len(csvrows) == 192
    by = {r[1]: r for r in csvrows}
    record = load("r156/Confirmacionrgb0.json")
    assert len(record) == 192 and len(by) == 192
    announced = {a["key"]: a["confirmed"] for a in record}
    for i, (a, b) in enumerate(zip(rows, old, strict=True)):
        pair = meta[i // 2]
        assert pair["slot"] == 2 * ((i // 2) % 4) and a["slot"] == pair["slot"] + i % 2
        assert a["seed"] == pair["seed"]
        assert 6 <= a["T"] < 8 if i % 2 == 0 else a["T"] is None
        assert all(
            a[k] == b[k]
            for k in ["key", "slot", "seed", "start", "T", "camera", "glove"]
        )
        assert pair["variants"]["rgb0"]["details"][i % 2]["rgbMAE"] == 0
        assert announced[a["key"]] == bool(a["event"])
        for j, m in enumerate(methods):
            assert by[a["key"]][6 + j] == (str(a[m]["t90"]) if a[m] else "")
        for r in (a, b):
            assert not score(r, r["event"])["future"]
            if r["idx"] is None:
                assert r["event"] is None
        if a["idx"] is not None and b["idx"] is not None:
            common.add(a["key"])
    assert len(common) == comp["common"] and common == set(traces)
    for name, rr in (("rgb0", rows), ("crf27", old)):
        block = comp["all"][name]
        assert block["metrics"] == {m: stats(rr, m) for m in methods}
        assert block["lostPositive"] + block["lostControl"] == sum(
            r["idx"] is None for r in rr
        )
    for kind, field in comp["benefits"].items():
        assert field["delta"] == stats(rows, "event")[kind] - stats(old, "event")[kind]
    for channels in traces.values():
        assert set(channels) == {"direct", "fixed", "free", "atlas", "directAtlas"}
        assert all(
            len(v) == 38 and all(map(math.isfinite, v)) for v in channels.values()
        )
    for name, block in comp["stages"].items():
        ref = "directAtlas" if name == "atlas" else "direct"
        mae = sum(
            abs(a - b) for ch in traces.values() for a, b in zip(ch[name], ch[ref])
        ) / (38 * len(common))
        assert abs(mae - block["contrast"]["mean"]) <= 1.01e-5
        assert 0 <= block["valid"] <= comp["commonPositive"]
        assert set(block["fp"]) <= {
            r["key"] for r in rows if r["key"] in common and r["T"] is None
        }
    for name, rr in (("direct", rows), ("free", old)):
        s = stats([r for r in rr if r["key"] in common], "event")
        stage = comp["stages"][name]
        assert stage["valid"] == s["valid"] and sorted(stage["fp"]) == s["fpKeys"]
    test = load("r161/Intervenciones.json")
    assert len(test) == 6
    assert (
        test["original"]["current"]["valid"]
        == stats(load("r161/LecturasEstres.json"), "event")["valid"]
    )
    real = load("r160/Compatibilidad.json")
    assert sum(real["source"].values()) == sum(real["base"].values()) == real["total"]
    assert (
        sum(real["fit"].values()) == sum(real["crop"].values()) == real["incompatible"]
    )
    print(len(common), "registros comunes de 192. Señales y comparaciones verificadas.")


if __name__ == "__main__":
    verify()
