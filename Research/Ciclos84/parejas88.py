"""Índices de compañeros para la pérdida de entrenamiento, nunca rasgos de inferencia."""

import numpy as np
from datos import read, write, ROOT, CACHE, sha


def create():
    source = CACHE / "86/banco86.npz"
    assert sha(source) == read(ROOT / "r86/Banco.json")["sha"]
    rows = [
        r for r in read(ROOT.parent / "Optica83/Lecturas.json") if r["idx"] is not None
    ]
    with np.load(source) as f:
        data = dict(f)
    stats = {}
    for j, name in enumerate(("entrena", "verifica")):
        label = data[name + "_label"]
        group = [r for r in rows if int(r["seed"] % 7 == 0) == j]
        begin = len(label) - len(group)
        assert (label[:begin, 3] < -8).all() and (label[begin:, 3] > -8).all()
        ids = {(r["seed"], r["slot"]): i for i, r in enumerate(group, begin)}
        pair = np.arange(len(label))
        for i, r in enumerate(group, begin):
            assert bool(label[i, 0]) == (r["T"] is not None)
            alt = {0: 6, 6: 0, 2: 7, 7: 2, 8: 3, 9: 3, 3: 9}.get(r["slot"])
            q = ids.get((r["seed"], alt), i)
            assert label[q, 0] == label[i, 0] and abs(label[q, 1] - label[i, 1]) < 0.10
            pair[i] = q
        data[name + "_label"] = np.column_stack([label, pair.astype("f")])
        stats[name] = dict(
            profiles=len(label), anchors=int((pair != np.arange(len(pair))).sum())
        )
    dest = CACHE / "88/banco88.npz"
    np.savez_compressed(dest, **data)
    stats.update(shape=[38, 115], sha=sha(dest))
    write(ROOT / "r88/Banco.json", stats)
    print(stats)


if __name__ == "__main__":
    create()
