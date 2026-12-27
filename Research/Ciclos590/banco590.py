"""Bancos por familia. Solo entrena y verifica se empaquetan para Cloud Run."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from observacion576 import features

from optica590 import observe

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos590"
BLOCKS = {
    "entrena": (5910000, 3072),
    "verifica": (5914000, 320),
    "desarrollo": (5915000, 400),
    "calibra": (5916000, 400),
    "nuevo": (5917000, 640),
    "adverso": (5918000, 640),
    "externo": (5930000, 400),
    "replica": (5935000, 640),
}


def pack(task):
    seed, name = task
    training = name in ("entrena", "verifica")
    if name == "externo":
        from desafio594 import family

        cases = family(seed)
    else:
        from fisica590 import family

        hard = name == "adverso" or (
            name not in ("nuevo", "replica")
            and np.random.default_rng([seed, 590]).random() < 0.36
        )
        cases = family(seed, shift=hard)
    assert len(cases) == 8 and cases[0][0] == "llega" and cases[-1][0] == "pendiente"
    xx = []
    yy = []
    rows = []
    for i, (kind, d, p, z, q, pos, *extra) in enumerate(cases):
        xx.append(observe(z, q, pos, *extra))
        if training:
            yy.append(np.r_[int(i == 0), d, np.ravel(p)])
        else:
            yy.append(features(z, q, pos))
            rows.append(
                {
                    "id": f"{seed}.{i}",
                    "grupo": seed,
                    "caso": kind,
                    "verdad": float(d) if i == 0 else None,
                }
            )
    return np.stack(xx), np.array(yy, dtype="f"), rows


def frames():
    from nativo594 import samples

    xx = []
    yy = []
    rows = []
    for key, g, kind, d, z, q, pos in samples():
        valid = bool(np.isfinite(z).all() and np.isfinite(q).all())
        xx.append(observe(z, q, pos) if valid else np.zeros((101, 24), "f"))
        prefix = np.isfinite(z[:101]).all() and np.isfinite(q[:101]).all()
        yy.append(features(z, q, pos) if prefix else np.full((101, 60), np.nan, "f"))
        rows.append(
            {
                "id": str(key),
                "grupo": int(g),
                "caso": kind,
                "verdad": float(d) if kind == "llega" else None,
                "valida": valid,
            }
        )
    return [(np.stack(xx), np.stack(yy), rows)]


def generate(name):
    if name == "cuadros":
        batches = frames()
    else:
        start, n = BLOCKS[name]
        with ProcessPoolExecutor(6) as pool:
            batches = list(
                pool.map(
                    pack, [(i, name) for i in range(start, start + n)], chunksize=6
                )
            )
    a, b, c = zip(*batches)
    a = np.concatenate(a)
    b = np.concatenate(b)
    print(name, len(a), flush=True)
    assert np.isfinite(a).all()
    if name in ("entrena", "verifica"):
        assert b.shape == (len(a), 103) and np.isfinite(b).all()
        return {name + "_x": a, name + "_label": b}
    np.savez(WORK / f"{name}_x.npz", x=b[:, :81], largo=b, optica=a)
    (WORK / f"{name}_y.json").write_text(
        json.dumps([r for group in c for r in group], allow_nan=False)
    )


def training():
    from fisica590 import CASES as NAMES

    data = {**generate("entrena"), **generate("verifica")}
    dest = WORK / "nube/banco591.npz"
    np.savez_compressed(dest, **data)
    meta = {
        "input": sha256(dest.read_bytes()).hexdigest(),
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        "seeds": BLOCKS,
        "cases": NAMES,
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    (WORK / "nube").mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        if name == "train":
            training()
        else:
            generate(name)
