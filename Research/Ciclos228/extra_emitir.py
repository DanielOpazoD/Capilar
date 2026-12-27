"""Ejecutar en lotes la prueba adicional y verificar una selección desde los originales."""

from puente import OUT, ROOT, cases, bridge, evaluate, digest
from sello232 import verify
from rutas228 import read, write
import numpy as np
from concurrent.futures import ProcessPoolExecutor


def batch(k):
    from reloj178 import clocks
    from lector232 import process

    folder = OUT / k
    rr = read(folder / "Lecturas.json")
    x = np.load(folder / "x.npy")
    x[:, :, :178] = 0
    rows = [
        r for r in rr if r["idx"] is not None and r["diagnostic"]["anatomy"]["accepted"]
    ]
    predictions = {}
    for i in range(0, len(rows), 64):
        subset = rows[i : i + 64]
        raw = []
        for r in subset:
            with np.load(folder / "raw" / (r["key"] + ".npz")) as f:
                raw.append(f["x"])
        results = process(
            np.stack(raw),
            x[[r["idx"] for r in subset]],
            *clocks(subset),
            np.array([r["onset"] for r in subset]),
        )
        predictions.update({r["key"]: v for r, v in zip(subset, results, strict=True)})
    print("Registros", k, len(rows), flush=True)
    return predictions


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    verify()
    assert all(
        digest(ROOT / k) == v for k, v in read(ROOT / "SelloPuente.json").items()
    )
    pred = batch("173") | batch("estres")
    clips = list(cases())
    assert len(clips) == 576
    output = []
    indices = []
    for i, (r, p) in enumerate(clips):
        result = pred.get(r["key"], {})
        out = {k: r[k] for k in ("key", "seed", "start", "T", "sha")}
        out.update({k: result.get(k) for k in ("220", "226", "232")})
        out["raw"] = result.get("checks232", [None])[0]
        out["puente"] = bridge(out)
        output.append(out)
        if (
            i % 72 == 0
            or len(set(bool(out[k]) for k in ("220", "226", "232", "puente"))) > 1
        ):
            indices.append(i)
    print("Relecturas", len(indices), flush=True)
    with ProcessPoolExecutor(4) as pool:
        for i, v in zip(
            indices, pool.map(evaluate, [clips[j] for j in indices]), strict=True
        ):
            for k in ("220", "226", "232", "puente"):
                assert bool(output[i][k]) == bool(v[k])
                if v[k]:
                    assert abs(output[i][k]["t90"] - v[k]["t90"]) < 0.001
    write(ROOT / "ExtraLotes.json", output)
