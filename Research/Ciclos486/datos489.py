"""Entrenamiento exclusivamente histórico, con las cinco series de 484 ya cerradas."""

import hashlib
import json
import numpy as np
from rutas490 import HERE, WORK

PREV = WORK.parent / "ciclos480"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def waves484():
    for tag in ("desarrollo", "examen", "replica", "extra", "repeticion"):
        rows = json.loads((PREV / f"aligned{tag}.json").read_text())
        with np.load(PREV / f"signals{tag}.npz", allow_pickle=False) as z:
            x = z["x"]
        assert x.shape == (len(rows), 19, 372)
        for i in range(0, len(rows), 9):
            seed = rows[i]["seed"]
            meta = json.loads((PREV / f"banco/meta/{seed}.json").read_text())
            assert [r["case"] for r in meta] == ["llega"] * 3 + ["detenida"] * 3 + [
                "nula"
            ] * 3
            labels = []
            for r, v in zip(rows[i : i + 9], meta, strict=True):
                assert all(
                    r[k] == v[k]
                    for k in ["T", "key", "seed", "sha", "case", "crf", "start", "pair"]
                )
                offset = (r["origin"] - r["start"]) if r["valid"] else 0
                curve = np.interp(
                    (0.5 + np.arange(38) * 0.25 + offset) * 30,
                    np.arange(301),
                    v["recovery"] or [0.0] * 301,
                )
                labels.append(
                    [
                        v["T"] or 0,
                        int(v["case"] == "detenida"),
                        int(r["valid"]),
                        seed % 4,
                        *curve,
                    ]
                )
            yield seed, x[i : i + 9], np.array(labels, dtype="f")


def export():
    card = json.loads((HERE.parent / "Ciclos480/nube/matrices.json").read_text())
    src = PREV / "nube/banco483.npz"
    assert digest(src) == card["input"]
    with np.load(src, allow_pickle=False) as z:
        datasets = {k: [z[k]] for k in z.files}
    seeds = card["seeds"]
    seen = set(sum(seeds.values(), []))
    for seed, x, y in waves484():
        assert seed not in seen
        seen.add(seed)
        part = "verifica" if (seed % 1000 - 1) % 6 == 0 else "entrena"
        seeds[part].append(seed)
        datasets[part + "_x"].append(x)
        datasets[part + "_label"].append(y)
    a = {k: np.concatenate(v).astype("f") for k, v in datasets.items()}
    assert len(seen) == 472 and not set(seeds["entrena"]) & set(seeds["verifica"])
    for k, v in seeds.items():
        assert len(a[k + "_label"]) == len(a[k + "_x"]) == 9 * len(v)
        assert min(v) > 0 and max(v) < 31041001
        y = a[k + "_label"].reshape(-1, 9, 42)
        assert (
            (y[:, :3, 0] > 0).all()
            and (y[:, 3:, 0] == 0).all()
            and (y[:, 3:6, 1] == 1).all()
        )
        assert np.all(y[:, :, 3] == y[:, :1, 3])
    dst = WORK / "nube/banco489.npz"
    np.savez_compressed(dst, **a)
    info = dict(
        n=len(a["entrena_x"]),
        v=len(a["verifica_x"]),
        seeds=seeds,
        input=digest(dst),
        previous=card["input"],
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in a.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info["n"], info["v"], flush=True)


if __name__ == "__main__":
    export()
