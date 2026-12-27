"""Exportar exclusivamente tensores simulados de desarrollo."""

import hashlib, json
from collections import Counter
from pathlib import Path
import numpy as np
from perfiles366 import TAGS, NEWNAMES, get
from intermedio368 import verify_cache, input_cache
from tejido343 import realign

HERE = Path(__file__).resolve().parent
W = HERE.parents[1] / "build/ciclos372"


def tensor(inputs):
    blocks = []
    for k in ("std", "minus", "plus"):
        x, v = inputs[k]
        blocks.append(
            np.concatenate([x, np.broadcast_to(v[:, None, :], (len(v), 38, 10))], 2)
        )
    return np.stack(blocks, 1).astype("f")


def export(tags):
    samples = []
    for tag in tags:
        verify_cache(tag)
        rr, z = get(tag)
        for r, x, ok, start in zip(
            rr, tensor(input_cache(tag)), z["valid"], z["start"], strict=True
        ):
            y = [
                r["T"] or 0,
                int(r["case"] == "detenida"),
                *realign(r["latent"], start - r["start"]),
            ]
            samples.append((r, x, y, ok))
    count = Counter(r["sha"] for r, *_ in samples)
    keep = [(x, y) for r, x, y, ok in samples if count[r["sha"]] == 1 and ok]
    return (
        samples,
        np.array([x for x, _ in keep], "f"),
        np.array([y for _, y in keep], "f"),
    )


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    arrays = {}
    stats = {}
    sets = []
    for name, tags in [
        ("entrena", [t for t in TAGS if t not in ("Adicional", "Regresion")]),
        ("verifica", NEWNAMES),
    ]:
        samples, x, y = export(tags)
        group = {int(r["seed"]) for r, *_ in samples}
        sets.append((group, {r["sha"] for r, *_ in samples}))
        arrays[name + "_x"] = x
        arrays[name + "_label"] = y
        stats[name] = dict(n=len(samples), hands=len(group), used=len(x))
    assert not any(a & b for a, b in zip(*sets))
    assert all(np.isfinite(x).all() for x in arrays.values())
    p = W / "nube/banco372.npz"
    np.savez_compressed(p, **arrays)
    card = dict(
        input=sha(p),
        source=sha(Path(__file__)),
        stats=stats,
        hashes={k: hashlib.sha256(x.tobytes()).hexdigest() for k, x in arrays.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(stats)


if __name__ == "__main__":
    main()
