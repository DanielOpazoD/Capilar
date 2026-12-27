"""Comparación exploratoria posterior al cierre. No elige otro candidato."""

import csv
import numpy as np
import torch
from campo102 import ROOT, read, write
from motor102 import dataset, fixed, inference
from evidencia102 import sigmoid, AXIS
from verificar import score
from diagnostico import optical, rejection


def compare():
    path = ROOT / "r107"
    read(path / "Dictamen.json")
    results = {}
    diag = {}
    for name, bank in [
        ("principal", 107),
        ("deriva", "deriva"),
        ("reto", "estres"),
        ("anterior", 101),
    ]:
        rows, a = dataset(bank)
        diag[name] = {}
        candidates = {85: a.anchor}
        records = []
        signals = {}
        for k in range(102, 107):
            nets, p, module = fixed(k)
            out = inference(module, nets, a)
            diag[name][k] = optical(rows, out, name)
            if k == 106:
                diag[name]["rejection"] = rejection(rows, a, out, p, module)
                dev = read(ROOT / "r106/Desarrollo.json")
                assert not dev["available"] and p["previous"] == 85
                shadow = {**p, "cuts": dev["initialCuts"]}
                diag[name]["unblocked"] = rejection(rows, a, out, shadow, module)
                alt = module.apply(a, candidates[85], out, shadow)[0]
            candidates[k] = module.apply(a, candidates[p["previous"]], out, p)[0]
            signals[k] = sigmoid(out[0]).mean(1)
        metrics = {}
        candidates["106_sombra"] = alt
        for r in rows:
            i = r["idx"]
            row = dict(key=r["key"], hand=r["seed"], slot=r["slot"], truth=r["T"])
            for k, values in candidates.items():
                row[k] = r["origin"] if i is None else values[i]
            records.append(row)
        for k in candidates:
            summary = {}
            for band, want in [
                ("all", lambda r: True),
                ("slow", lambda r: (r["T"] or 0) >= 6),
                ("late", lambda r: (r["T"] or 0) >= 8),
            ]:
                pairs = [
                    (r, item[k], item[85]) for r, item in zip(rows, records) if want(r)
                ]
                vals = [score(r, b) for r, b, _ in pairs]
                err = [z["error"] for z in vals if z["valid"]]
                summary[band] = dict(
                    n=len(pairs),
                    positive=sum(bool(r["T"]) for r, _, _ in pairs),
                    valid=len(err),
                    hit=sum(z["hit"] for z in vals),
                    mae=float(np.mean(err)) if err else None,
                    fp=sum(z["fp"] for z in vals),
                    newFP=sum(
                        z["fp"] and not score(r, old)["fp"]
                        for z, (r, _, old) in zip(vals, pairs)
                    ),
                )
            metrics[k] = summary
        if bank == 101:
            episode = {}
            for r, row in zip(rows, records):
                if r["seed"] != 4305038 or r["slot"] not in (2, 3, 7, 8, 9):
                    continue
                i = r["idx"]
                episode[r["slot"]] = dict(
                    record=row, prob={k: sig[i].tolist() for k, sig in signals.items()}
                )
            write(path / "Episodio.json", dict(times=AXIS.tolist(), variants=episode))
        else:
            expected = read(
                path
                / (
                    "Lecturas"
                    + {"principal": "", "deriva": "Deriva", "reto": "Reto"}[name]
                    + ".json"
                )
            )
            sel = read(path / "Cierre.json")["champion"]
            assert all(
                r["key"] == item["key"] and r["event"] == item[sel]
                for r, item in zip(expected, records, strict=True)
            )
        with (path / f"Lectores-{name}.csv").open("w", newline="") as fd:
            w = csv.writer(fd)
            w.writerow(["clave", "mano", "variante", "T90"] + list(candidates))
            for r in records:
                w.writerow(
                    [r["key"], r["hand"], r["slot"], r["truth"]]
                    + [(r[k] or {}).get("t90") for k in candidates]
                )
        results[name] = metrics
        print(
            name,
            [
                (k, m["all"]["valid"], m["all"]["hit"], m["all"]["fp"])
                for k, m in metrics.items()
            ],
            flush=True,
        )
    write(path / "Comparadores.json", results)
    write(path / "Contrastes.json", diag)


if __name__ == "__main__":
    torch.set_num_threads(1)
    compare()
