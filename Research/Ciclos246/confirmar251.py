"""Confirmación adicional de 48 manos lentas, separada del examen principal."""

from metricas251 import ROOT, report, compare, KEYS, read, matched
from comparar251 import groups
import json, sys


def decode():
    import torch
    from rutas246 import T
    from sello250 import verify
    from lector250 import batch
    import numpy as np

    verify()
    torch.set_num_threads(1)
    path = T / "entradas"
    with np.load(path / "Zestres.npz") as f:
        preds = batch(dict(f), np.load(T / "contraste/Zestres.npy"))
    meta = read(path / "Zestres.json")
    for r in meta:
        i = r.pop("index")
        if i is not None:
            r.update(preds[i])
        else:
            r.update({"250": None, "via": "sin seguimiento"})
    verify()
    return meta


def analyze(rows):
    trial, _, old = groups()
    assert len(rows) == 384 and len({r["seed"] for r in rows}) == 48
    assert len({r["key"] for r in rows}) == 384
    for col in ("seed", "key"):
        assert {r[col] for r in rows}.isdisjoint({r[col] for r in trial + old})
    assert all(r["T"] is None or 6 <= r["T"] < 8 for r in rows)
    assert sum(r["T"] is not None for r in rows) == 192
    return dict(
        sets={
            name: {k: report(v, k) for k in KEYS}
            for name, v in [
                ("total", rows),
                ("base", [r for r in rows if r["contrast"] == 1]),
                ("alto", [r for r in rows if r["contrast"] > 1]),
            ]
        },
        paired=matched(rows, "244"),
        new=[
            r["key"] for r in rows if compare(r, "250")[1] and not compare(r, "244")[1]
        ],
    )


if __name__ == "__main__":
    a = ROOT / "Extra.json"
    if "--extraer" in sys.argv:
        out = decode()
        with a.open("x") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
            f.write("\n")
    b = analyze(read(a))
    path = ROOT / "Confirmacion.json"
    if not path.exists():
        path.write_text(
            json.dumps(b, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
        )
    assert b == read(path)
    print(
        "Confirmación",
        [
            (k, v["valid"], v["hit"], v["mae"], v["fp"])
            for k, v in b["sets"]["total"].items()
        ],
    )
