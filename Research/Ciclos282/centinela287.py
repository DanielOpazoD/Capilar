"""Autopsia posterior de la pareja 303 del archivo 275. Las decisiones selladas se conservan."""

from metricas287 import ROOT, read
from examen287 import store
import numpy as np
import csv, sys


def generate():
    from reticula282 import matrix, raw
    from rutas282 import BUILD
    from lector286 import batch
    from sello286 import verify
    import torch

    torch.set_num_threads(1)
    verify()
    rows = read(matrix("Lestres") / "Lestres.json")
    records = sorted(
        (r for r in rows if r["seed"] == 20300060), key=lambda r: r["slot"]
    )
    assert len(records) == 8
    indices = [r["index"] for r in records]
    with np.load(matrix("Lestres") / "Lestres.npz") as f:
        a = {k: f[k][indices] for k in f.files}
    trace = {}
    results = batch(a, raw("Lestres")[indices], trace)
    with (ROOT.parent / "Ciclos270/banco/Gemelos275.csv").open() as f:
        manifest = {
            int(r["slot"]): r for r in csv.DictReader(f) if r["seed"] == "20300060"
        }
    with np.load(BUILD / "ciclos270/banco/luz/estres.npz") as f:
        sig = dict(zip(f["keys"], f["canonical"]))

    def fmt(x):
        return np.rint(1000000 * (1 - x)).astype(int).tolist()

    data = []
    for j, (r, estimate) in enumerate(zip(records, results, strict=True)):
        ref = manifest[j - j % 2]
        data.append(
            dict(
                key=r["key"],
                slot=j,
                scene=ref["intervention"],
                actual=r["T"],
                pixel=float(ref["pixelSeconds"]),
                origin=float(a["start"][j] - r["start"]),
                via=estimate["via"],
                t=estimate["286"],
                signal=fmt(sig[r["key"]]),
                **{k: fmt(v[j]) for k, v in trace.items()},
            )
        )
    store("Centinela287.json", data)


def verify_case():
    data = read(ROOT / "Centinela287.json")
    prior = {r["key"]: r for r in read(ROOT / "lecturas/Lestres.json")}
    for z in data:
        r = prior[z["key"]]
        assert z["via"] == r["via"] and bool(z["t"]) == bool(r["286"])
        if z["t"]:
            assert abs(z["t"]["t90"] - r["286"]["t90"]) < 0.001
        assert all(
            len(z[k]) == 38
            for k in ["absolute", "fused", "corrected", "optical", "signal"]
        )
        print(
            z["slot"],
            z["scene"],
            z["via"],
            round(max(z["signal"]) / 10000, 4),
            round(np.mean(z["corrected"][-6:]) / 10000, 2),
        )
    u, v = data[4:6]
    assert u["t"] is None and v["actual"] is None and v["t"]["t90"] < v["pixel"]
    assert max(v["signal"]) < 900000 and u["signal"][:30] == v["signal"][:30]


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate()
    verify_case()
