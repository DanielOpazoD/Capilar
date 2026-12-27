"""Aprendizaje regional y temporal centrado en los ocho segundos."""

from pathlib import Path
import json, hashlib
import numpy as np
from datos470 import sample

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos480"
OLD = WORK.parent / "ciclos474"


def fuse(temporal, spatial):
    """19 pares de cuartos de segundo, alineados con una muestra espacial por par."""
    if temporal.shape != (38, 124) or spatial.shape != (19, 124):
        raise ValueError("Formato de observaciones incompatible")
    x = np.concatenate((temporal.reshape(19, 248), spatial), axis=1).astype("f")
    if not np.isfinite(x).all():
        raise ValueError("Observaciones no finitas")
    return x


def history(num, tag):
    d = WORK.parent / f"ciclos{num - 4}"
    local = d / f"local{num - 4}" if num >= 472 else d.parent / "ciclos462/local462"
    rows = json.loads((d / f"{num}{tag}.json").read_text())
    x = np.load(d / f"{num}{tag}.npy")
    assert len(x) == len(rows)
    for i in range(0, len(rows), 9):
        seed = rows[i]["seed"]
        meta = json.loads((d / f"banco/meta/{seed}.json").read_text())
        assert [r["case"] for r in meta] == ["llega"] * 3 + ["detenida"] * 3 + [
            "nula"
        ] * 3
        for j, (r, a) in enumerate(zip(rows[i : i + 9], meta, strict=True)):
            assert r["seed"] == seed and all(
                a[k] == r[k] for k in ("sha", "key", "case", "T", "pair", "crf")
            )
            with np.load(local / (r["key"] + ".npz"), allow_pickle=False) as z:
                assert z["sha"].item() == r["sha"]
                z = sample(z)
            recovery = np.array(
                a["recovery"] if a["recovery"] is not None else [0] * 301
            )
            offset = (r["origin"] - r["start"]) if r["valid"] else 0
            curve = np.interp(
                (np.arange(38) / 4 + 0.5 + offset) * 30, np.arange(301), recovery
            )
            yield (
                seed,
                fuse(x[i + j], z),
                [
                    r["T"] or 0,
                    int(a["case"] == "detenida"),
                    int(r["valid"]),
                    seed % 4,
                    *curve,
                ],
            )


def export():
    sets = {"entrena": [], "verifica": []}
    hands = {k: set() for k in sets}
    sources = {}
    for num in (460, 466, 472, 478):
        for tag in ["desarrollo", "examen", "replica", "extra"] + (
            ["confirmacion"] if num == 472 else []
        ):
            for seed, x, y in history(num, tag):
                part = "verifica" if (seed % 1000 - 1) % 6 == 0 else "entrena"
                hands[part].add(seed)
                sets[part].append((x, y))
                sources[seed] = num
        print(num, len(sources), flush=True)
    assert not hands["entrena"] & hands["verifica"] and len(sources) == 328
    for k in sets:
        assert len(sets[k]) == 9 * len(hands[k])
    arrays = {
        k + "_" + name: np.array([a[i] for a in rows], dtype="f")
        for k, rows in sets.items()
        for i, name in enumerate(("x", "label"))
    }
    dst = WORK / "nube/banco483.npz"
    np.savez_compressed(dst, **arrays)
    card = dict(
        n=len(sets["entrena"]),
        v=len(sets["verifica"]),
        seeds={k: sorted(v) for k, v in hands.items()},
        input=hashlib.sha256(dst.read_bytes()).hexdigest(),
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in arrays.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
