"""Autopsia de la primera regresión de 262. Queda al margen de los predictores."""

from metricas263 import ROOT, read, compare
import json, sys
import numpy as np

KEY = "02fe013a97c3f1963c07b2db"
DEST = ROOT / "Gemelo.json"


def build():
    from rutas258 import LAST, BUILD
    from regiones259 import reconstruct

    source = BUILD / "ciclos210/banco"
    pair = read(source / "173/testigo/11300102.json")[2:4]
    pos, neg = pair
    assert neg["key"] == KEY and neg["paired82"] == pos["key"]
    assert pos["T"] and neg["T"] is None
    keys = [v["key"] for v in pair]
    with np.load(source / "luz/173.npz") as reference:
        ids = [reference["keys"].tolist().index(k) for k in keys]
        truth = 1 - reference["canonical"][ids].astype(float)
    meta = read(LAST / "entradas/215.json")
    profile = [next(r["index"] for r in meta if r["key"] == k) for k in keys]
    a = np.load(LAST / "entradas/215.npz")
    x = a["profile"][profile]
    observed, fixed = reconstruct(x, dict(np.load(ROOT / "Regiones259.npz")))

    def compute(y):
        z = y[:, 0:2, :, 0].mean(1)
        v = y[:, -4:, :, 0].mean(1)
        return (
            (0.1 * z - v) / np.hypot(0.045, np.diff(y[:, :, :, 0], axis=1).std(1))
        ).tolist()

    data = dict(
        keys=keys,
        visible=truth.tolist(),
        time=(0.5 + 0.25 * np.arange(38)).tolist(),
        limit=1 - neg["ceiling"],
        firstPixel=neg["firstDifference82"] / neg["fps"] - neg["start"],
        optical=a["rg"][profile, 5].tolist(),
        raw=compute(observed),
        fixed=compute(fixed),
        difference=abs(x[0] - x[1]).max(1).astype(float).tolist(),
    )
    DEST.write_text(json.dumps(data, allow_nan=False, indent=1) + "\n")


def check():
    d = read(DEST)
    rows = read(ROOT / "lecturas/215.json")
    a, b = [next(r for r in rows if r["key"] == k) for k in d["keys"]]
    assert (
        compare(a, "262")[0] < 0.5
        and compare(b, "262")[1]
        and not b["244"]
        and not b["256"]
    )
    assert (
        a["seed"] == b["seed"] and a["262"]["onset"] == b["262"]["onset"] == b["start"]
    )
    assert min(d["optical"]) > 1.5 and np.min(d["fixed"]) > 0
    assert max(d["visible"][0]) > 0.9 > max(d["visible"][1])
    assert len(d["time"]) == len(d["difference"]) == 38
    print(
        "G/R",
        d["optical"],
        "regiones",
        d["fixed"],
        "diferencia desde",
        d["time"][int(np.argmax(np.array(d["difference"]) > 0))],
    )
    print("máximos", np.max(d["visible"], 1), "primer píxel", d["firstPixel"])
    return dict(
        d,
        readings=[r["262"]["t90"] for r in [a, b]],
        scores=[r["scores"][12] for r in [a, b]],
        truth=a["T"],
    )


if __name__ == "__main__":
    if "--generar" in sys.argv:
        build()
    check()
