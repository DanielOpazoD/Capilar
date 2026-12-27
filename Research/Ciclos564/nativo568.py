"""Comprobación en cuadros 1080p con la misma captura de 21 zonas que usa el laboratorio."""

import argparse
import csv
import gzip
import json
from pathlib import Path

from anillo568 import analyze
from lotes564 import HERE

bundle = HERE / "muestras/nativo568.json.gz"


def pack(root):
    trials = json.loads((root / "pruebas.json").read_text())
    assert len(trials) == len(set(q["file"] for q in trials)) == 72
    signals = {}
    for q in trials:
        signals[q["file"]] = json.loads((root / q["file"]).read_text())
    for k in range(8):
        assert signals[f"p{k}-1.json"] == signals[f"p{k}-8.json"]
        assert signals[f"p{k}-1.json"] != signals[f"p{k}-7.json"]
    raw = json.dumps(
        dict(plan=trials, signals=signals), sort_keys=True, separators=(",", ":")
    ).encode()
    with bundle.open("xb") as f:
        f.write(gzip.compress(raw, mtime=0, compresslevel=6))


def data():
    with gzip.open(bundle, "rt") as f:
        blob = json.load(f)
    for q in blob["plan"]:
        yield q, blob["signals"][q["file"]]


def metrics(rows, col):
    events = [r for r in rows if r["kind"] == "llega"]
    pending = [r for r in rows if r["kind"] == "pendiente"]
    controls = [r for r in rows if r["kind"] not in ("llega", "pendiente")]
    errors = [abs(e[col] - e["d"]) for e in events if e[col] is not None]

    def hit(r, k):
        return r[k] is not None and abs(r[k] - r["d"]) < 0.5

    return dict(
        visibles=len(events),
        cifras=len(errors),
        aciertos=sum(e < 0.5 for e in errors),
        mae=sum(errors) / len(errors) if errors else None,
        controles=len(controls),
        fp=sum(e[col] is not None for e in controls),
        nuevosFP=sum(e[col] is not None and e["base"] is None for e in controls),
        tipos={
            k: sum(e[col] is not None and e["kind"] == k for e in controls)
            for k in ("detenida", "nula", "extendida", "local")
        },
        anticipadas=sum(e[col] is not None for e in pending),
        pendientes=len(pending),
        ganados=sum(hit(r, col) and not hit(r, "base") for r in events),
        perdidos=sum(hit(r, "base") and not hit(r, col) for r in events),
    )


def evaluate():
    rows = []
    for trial, signal in data():
        d = analyze(signal, trial["releaseUS"])
        assert d["t90"] is None and d["cuadros"] == 361
        a, b = d["sinCorregir"], d["conTestigos"]
        x, y = a["cruceOptico"], b["cruceOptico"]
        rows.append(
            dict(
                **trial,
                base=x,
                corregida=y,
                conjunta=y if x is not None else None,
                motivoBase=a["estado"],
                motivoCorregida=b["estado"],
            )
        )
    out = {}
    for section, select in [
        ("plana", lambda p: p < 4),
        ("mancha", lambda p: p >= 4),
        ("todo", lambda p: True),
    ]:
        sub = [e for e in rows if select(e["profile"])]
        out[section] = {k: metrics(sub, k) for k in ("base", "corregida", "conjunta")}
    with (HERE / "Nativo568.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (HERE / "Nativo568.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out["todo"])
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capturas", type=Path)
    src = cli.parse_args().capturas
    if src:
        pack(src)
    evaluate()
