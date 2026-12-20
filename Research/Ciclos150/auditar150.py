"""Auditar el contraste de formatos con la biblioteca estándar de Python."""

from verificar155 import ROOT, score, stats, measure
import csv, json, math

target = ROOT / "r150"


def read(s):
    return json.loads((target / s).read_text())


def verify():
    meta = read("Codec.json")
    comp = read("Comparacion.json")
    traces = read("Trazas.json")
    excluded = read("Exclusiones.json")
    assert len(meta) == len(traces) == 96
    keys = [v for d in meta for v in d["keys"]]
    assert len(set(keys)) == 192 and [r["seed"] for r in meta] == list(
        range(7300001, 7300097)
    )
    table = {
        r["key"]: r for r in json.loads((ROOT / "r155/LecturasEstres.json").read_text())
    }
    assert set(comp["results"]) == {"crf27", "crf18", "hevc10", "rgb0"}
    orig = [table[k] for k in keys]
    common = set(keys)
    for k, res in comp["results"].items():
        if k == "crf27":
            rows = orig
        else:
            rows = read("Lecturas" + k + ".json")
            assert read("Medidas" + k + ".json") == measure(rows, k)
            gate = read("Confirmacion" + k + ".json")
            with (target / ("Lecturas" + k + ".csv")).open() as f:
                csvrows = list(csv.DictReader(f))
            for r, m, g in zip(rows, csvrows, gate, strict=True):
                assert (
                    r["key"] == m["toma"] == g["key"]
                    and bool(r["event"]) == g["confirmed"]
                )
                assert m["154"] == (str(r["event"]["t90"]) if r["event"] else "")
        for r, a in zip(rows, orig, strict=True):
            assert all(
                r[z] == a[z]
                for z in ["key", "seed", "T", "slot", "start", "glove", "camera"]
            )
            if r["idx"] is None:
                assert not r["event"]
                common.discard(r["key"])
            assert not score(r, r["event"])["future"]
        assert stats(rows, "event") == res["all"]["event"]
        assert res["newVs27"] == sorted(
            set(res["all"]["event"]["fpKeys"]) - set(stats(orig, "event")["fpKeys"])
        )
        for i, (c, case) in enumerate(zip(meta, traces, strict=True)):
            assert c["slot"] == 2 * (i % 4) and c["seed"] == case["seed"]
            assert c["variants"][k]["different"] == case["differ"][k]
            x, y = rows[i * 2 : i * 2 + 2]
            assert x["T"] == case["t"] and y["T"] is None
            for r, v in zip([x, y], case["data"][k], strict=True):
                assert v["registered"] == (r["idx"] is not None)
                assert v["y"] == (round(r["event"]["t90"], 5) if r["event"] else None)
                if v["free"]:
                    assert all(math.isfinite(t) for t in v["free"] + v["fixed"])
                    assert len(v["free"]) == len(v["fixed"]) == 38
        for group in ["positive", "negative"]:
            item = excluded[k][group]
            assert (
                item["total"] == 96
                and item["commonBounds"][0]
                <= item["observed"] / 96
                <= item["commonBounds"][1]
            )
    assert len(common) == comp["common"]
    assert all(
        bool(v["free"]) == (key in common)
        for c in traces
        for values in c["data"].values()
        for v, key in zip(values, meta[c["seed"] - 7300001]["keys"])
    )
    z = comp["results"]["rgb0"]
    assert z["pixelMAE"]["peak"] == 0.0 and z["tracking"]["absRG"]["peak"] == 0.0
    print(len(common), "perfiles comunes de 192, cuatro codificaciones verificadas")


if __name__ == "__main__":
    verify()
