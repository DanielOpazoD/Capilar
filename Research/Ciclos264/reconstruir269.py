"""Autopsia del error compartido en 215. Acceso al simulador solo después de decidir."""

from pathlib import Path
import json, sys
import numpy as np

ROOT = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


DEST = ROOT / "Caso215.json"


def run():
    from rutas264 import BUILD
    from reticula264 import raw, matrix
    from zonas266 import predict
    from lector268 import batch

    src = BUILD / "ciclos210/banco"
    original = read(src / "173/testigo/11300102.json")
    rows = read(ROOT / "lecturas/215.json")
    ids = [2, 3, 8, 9]
    meta = read(matrix("215") / "215.json")
    indices = [
        next(r["index"] for r in meta if r["key"] == original[j]["key"]) for j in ids
    ]
    with np.load(matrix("215") / "215.npz") as inputs:
        a = {k: inputs[k][indices] for k in inputs.files}
    rgb = raw("215")[indices]
    opt = predict(rgb, dict(np.load(ROOT / "Optica266.npz")))
    import torch

    torch.set_num_threads(1)
    inference = batch(a, rgb)
    with np.load(src / "luz/173.npz") as ref:
        curves = ref["canonical"][
            [list(ref["keys"]).index(original[j]["key"]) for j in ids]
        ]
    data = []
    for i, j in enumerate(ids):
        item = original[j]
        r = next(r for r in rows if r["key"] == item["key"])
        for k in ["256", "262", "264", "268"]:
            assert bool(inference[i][k]) == bool(r[k])
        est = 1 - opt[i, :, :, 2]
        score = inference[i]["scores"]
        data.append(
            dict(
                key=r["key"],
                slot=j,
                mode=item["mode"],
                programmed=(1 - curves[i]).tolist(),
                estimated=np.median(est, 1).tolist(),
                zones=est.tolist(),
                T=r["T"],
                offset=float(a["start"][i]) - r["start"],
                meanLate=1 - score[6],
                verifier=score[2],
                minVerifier=score[14],
                errorRange=score[7],
                time={
                    k: r[k]["t90"] if r[k] else None
                    for k in ["244", "256", "262", "264", "268"]
                },
            )
        )
    DEST.write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")


def check():
    a, b, c, d = read(DEST)
    assert b["programmed"] == c["programmed"] == d["programmed"]
    assert max(b["programmed"]) < 0.90 < max(a["programmed"])
    assert b["time"]["268"] and d["time"]["268"] and not c["time"]["268"]
    r = read(ROOT / "lecturas/215.json")
    for v in [a, b, c, d]:
        old = next(w for w in r if v["key"] == w["key"])
        assert old["T"] == v["T"] and old["seed"] == 11300102
        assert v["time"] == {k: old[k]["t90"] if old[k] else None for k in v["time"]}
        z = np.asarray(v["zones"])
        assert z.shape == (38, 4)
        np.testing.assert_allclose(np.median(z, 1), v["estimated"])
        np.testing.assert_allclose(np.median(z[-4:].mean(0)), v["meanLate"], atol=1e-6)
        print(
            v["mode"],
            "máximo programado",
            max(v["programmed"]),
            "último segundo",
            v["meanLate"],
            "verificador",
            v["verifier"],
            "268",
            v["time"]["268"],
        )


if __name__ == "__main__":
    if "--generar" in sys.argv:
        run()
    check()
