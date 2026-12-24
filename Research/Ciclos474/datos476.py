"""Matriz de entrenamiento óptico. Solo manos históricas."""

import json, hashlib
from pathlib import Path
import numpy as np
from datos470 import sample

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos474"
OLD = WORK.parent / "ciclos468"


def distortion(x, ref):
    """Diferencia cromática regional al final. Las zonas sin pares válidos no supervisan."""

    def chroma(z):
        a = z[-8:, :100].reshape(8, 25, 4)
        return 0.75 * a[:, :, 1] + 0.25 * a[:, :, 0] - a[:, :, 2], a[:, :, 3] > 0.5

    a, v = chroma(x)
    b, w = chroma(ref)
    count = (v & w).sum(0)
    mae = (abs(a - b) * (v & w)).sum(0) / np.maximum(count, 1)
    return np.where(count >= 4, np.minimum(1, mae / 0.035), -1)


def load(num, tag):
    d = WORK.parent / f"ciclos{num - 4}"
    local = OLD / "local468" if num == 472 else OLD.parent / "ciclos462/local462"
    rows = json.loads((d / f"{num}{tag}.json").read_text())
    for i in range(0, len(rows), 3):
        group = rows[i : i + 3]
        base = group[0]
        assert [r["crf"] for r in group] == [0, 18, 28] and len(
            {r["pair"] for r in group}
        ) == 1
        meta = json.loads((d / f"banco/meta/{base['seed']}.json").read_text())
        for r in group:
            a = next(k for k in meta if k["key"] == r["key"])
            assert a["sha"] == r["sha"] and a["T"] == r["T"]
            with np.load(local / (r["key"] + ".npz"), allow_pickle=False) as cache:
                assert cache["sha"].item() == r["sha"]
                x = sample(cache)
            if r["crf"] == 0:
                ref = x
            target = distortion(x, ref)
            seed = r["seed"]
            recovery = np.array(
                a["recovery"] if a["recovery"] is not None else [0] * 301
            )
            offset = (r["origin"] - r["start"]) if r["valid"] else 0
            # Supervisión alineada con el instante de retirada que estima el lector.
            curve = np.interp(
                (np.arange(1, 20) * 0.5 + offset) * 30,
                np.arange(len(recovery)),
                recovery,
            )
            yield (
                x,
                [
                    a["T"] or 0,
                    float(a["case"] == "detenida"),
                    int(x[:, 122].sum() >= 8),
                    seed % 4,
                    *curve,
                    *target,
                ],
                seed,
            )


def export():
    data = {k: [] for k in ("entrena", "verifica")}
    seeds = {k: set() for k in data}
    for num in (460, 466, 472):
        for tag in ["examen", "replica", "extra"] + (
            ["confirmacion"] if num == 472 else []
        ):
            for x, y, seed in load(num, tag):
                k = "verifica" if (seed % 1000 - 1) % 6 == 0 else "entrena"
                data[k].append((x, y))
                seeds[k].add(seed)
            print(num, tag, flush=True)
    assert (
        not seeds["entrena"] & seeds["verifica"]
        and sum(map(len, seeds.values())) == 216
    )
    arrays = {
        k + "_" + name: np.array([a[i] for a in rows], dtype="f")
        for k, rows in data.items()
        for i, name in enumerate(("x", "label"))
    }
    dst = WORK / "nube/banco477.npz"
    np.savez_compressed(dst, **arrays)
    card = dict(
        n=len(data["entrena"]),
        v=len(data["verifica"]),
        seeds={k: sorted(v) for k, v in seeds.items()},
        input=hashlib.sha256(dst.read_bytes()).hexdigest(),
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in arrays.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
