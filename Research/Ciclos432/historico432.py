"""Añadir las 48 manos de 430 a los cinco bancos históricos y cotejar sus salidas."""

import csv
import json
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Z6 = HERE.parents[1] / "build/ciclos432"
ZZ = Z6.parent / "ciclos426"


def run():
    import banco430
    import torch
    from datos402 import expand, observations
    from inferir414 import predict as pred418
    from inferir420 import predict as pred424
    from informacion405 import context
    from metricas430 import REFS
    from motor430 import policy

    torch.set_num_threads(1)
    blocks = []
    for tag in banco430.GROUPS:
        z = banco430.profiles(tag)
        blocks.append(expand(observations(z, banco430.inputs(tag)), z))
    x = np.concatenate(blocks)
    np.save(Z6 / "screen.npy", np.concatenate([np.load(ZZ / "screen.npy"), x]))
    with (HERE.parent / "Ciclos426/Evaluacion430.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (Z6 / "red.jsonl").open("w") as f, (ZZ / "red.jsonl").open() as src:
        shutil.copyfileobj(src, f)
        for r in rows:
            b = {
                k[9:]: float(v) for k, v in r.items() if k.startswith("conjunto_") and v
            }
            f.write(json.dumps({"conjunto": b}, allow_nan=False) + "\n")
    print("Perfiles y red preparados", flush=True)
    with (Z6 / "dev.jsonl").open("w") as dst:
        with (ZZ / "screen.jsonl").open() as src:
            for line in src:
                t, m, start, seed, w, p, q, a, rival, loss, c, b, fixed = json.loads(
                    line
                )
                out = policy(w, m, p, q, a, rival, loss, c, b, fixed)[0]
                prior = {k: out[k] for k in (*REFS, "final")}
                dst.write(
                    json.dumps(
                        [
                            t,
                            m,
                            start,
                            seed,
                            prior,
                            p,
                            q,
                            a,
                            rival,
                            loss,
                            c,
                            b["conjunto"],
                            fixed,
                        ],
                        allow_nan=False,
                    )
                    + "\n"
                )
        for r, s, q, p, a in zip(
            rows, banco430.read(), context(x), pred418(x), pred424(x), strict=True
        ):
            assert s["sha"] == r["sha"] and s["key"] == r["key"]
            prior = {}
            for k in (*REFS, "final"):
                prior[k] = (
                    None
                    if not r[k + "_side"]
                    else {
                        "side": int(r[k + "_side"]),
                        "at": float(r[k + "_at"]),
                        "t": float(r[k + "_t"]) if r[k + "_t"] else None,
                    }
                )
            b = {
                k[9:]: float(v) for k, v in r.items() if k.startswith("conjunto_") and v
            }
            dst.write(
                json.dumps(
                    [
                        s["T"],
                        s["m"],
                        s["start"],
                        s["seed"],
                        prior,
                        p["conjunto"],
                        q,
                        a["conjunto"],
                        float(r["rival"]),
                        float(r["loss417"]),
                        float(r["shared423"]),
                        b,
                        float(r["fijo426"]),
                    ],
                    allow_nan=False,
                )
                + "\n"
            )


if __name__ == "__main__":
    run()
