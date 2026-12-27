"""Extrae del archivo congelado 179 y de los bancos de desarrollo del 178."""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "Ciclos174"))
from datos174 import ROOT, W, profiles, read, tracked
from reloj178 import clocks, decide, design
from sello178 import verify


def archive(k):
    if k == 179:
        with np.load(W / "examen179.npz", allow_pickle=False) as f:
            return dict(f)
    out = {}
    for stage in ("net", "phys", "old"):
        with np.load(W / f"{stage}{k}.npz", allow_pickle=False) as f:
            assert not set(out) & set(f.files)
            out.update(dict(f))
    return out


def reference():
    truth = {}
    for b in ("173", "deriva", "estres"):
        with np.load(W / "banco" / "luz" / f"{b}.npz", allow_pickle=False) as f:
            for key, d, valid in zip(f["keys"], f["d"], f["valid"], strict=True):
                assert key not in truth
                if valid:
                    truth[key] = d[-3:].mean(dtype=float)
    return truth


def export(k):
    raw, _ = profiles(k)
    rows = tracked(raw)
    data = archive(k)
    policy = read(ROOT / "Politica.json")
    a = design(*clocks(rows), data, policy["cal"])
    keep, time, diag = decide(a, policy["clock"])
    if k == 179:
        answer = tracked(read(ROOT / "Lecturas.json"))
        assert [r["key"] for r in rows] == [r["key"] for r in answer]
        truth = reference()
        assert set(truth) == {r["key"] for r in rows}
        metadata = {}
        for bank in ("173", "deriva", "estres"):
            folder = W / "banco" / bank
            if bank == "173":
                full = [
                    v
                    for row in read(folder / "Lecturas.json")[::10]
                    for v in read(folder / row["arm"] / f"{row['seed']}.json")
                ]
            else:
                full = read(folder / "reto.json")
            for i, v in enumerate(full):
                if v["mode"] in ("brusca", "suave"):
                    assert (
                        v["paired82"] == full[i - 1]["key"]
                        and full[i - 1]["T"] is not None
                    )
                metadata[v["key"]] = v
    for i, r in enumerate(rows):
        sd = float(data["sd"][i])
        sustain = float(data["sustain"][i])
        # Operar en el mismo tipo numérico que la política original.
        scale_ok = bool(a["optical"][i, 0] < 0.026)
        stable = bool(a["optical"][i, 5] > 0.0)
        assert scale_ok == (sd < 0.026) and stable == (sustain > 0.0)
        confirms = bool(diag["primary"][i] or diag["extension"][i])
        assert bool(keep[i]) == (scale_ok and stable and confirms)
        geom = (
            bool((r["diagnostic"]["anatomy"] or {}).get("accepted"))
            if k == 179
            else True
        )
        if k == 179:
            record = answer[i]
            assert (record["reason"] == "incertidumbre óptica") == (
                geom and not (scale_ok and stable)
            )
            assert bool(record["178"]) == (geom and bool(keep[i]))
            assert abs(record["prob"] - float(diag["crossing"][i])) < 1e-6
            if record["178"]:
                assert abs(record["178"]["t90"] - time[i]) < 1e-6
        # En 155, 161 y 167 solo se analiza la regla previa a geometría.
        if k != 179 and not confirms:
            continue
        key = r["key"]
        mm = metadata[key] if k == 179 else {}
        out = {
            "banco": k,
            "grupo": r["bank"],
            "mano": r["seed"],
            "toma": r["slot"],
            "id": key,
            "condicion": mm.get("arm90", ""),
            "pareja": mm.get("paired82") if r["mode"] in ("brusca", "suave") else "",
            "camara": mm.get("camera81"),
            "contraste": mm.get("tissue81"),
            "dedos": mm.get("fingers"),
            "crf": mm.get("crf"),
            "guante": int(r["glove"]),
            "modo": r["mode"],
            "T": r["T"],
            "inicio": r["start"],
            "retirada": r["onset"],
            "geometria": int(geom) if k == 179 else "",
            "corrobora": int(confirms),
            "sd": sd,
            "persistencia": sustain,
            "deficit": float(data["deficit"][i]),
            "real": truth[key] if k == 179 else "",
            "fecha": float(time[i]),
            "mediana": float(a["when"][i]),
            "pcruce": float(diag["crossing"][i]),
        }
        for field in ("136", "154", "166", "172", "178"):
            out["t" + field] = (answer[i][field] or {}).get("t90") if k == 179 else ""
        yield out


if __name__ == "__main__":
    verify()
    output = [r for k in (155, 161, 167, 179) for r in export(k)]
    with (HERE / "Observaciones.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=output[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(len(output), "filas verificadas")
