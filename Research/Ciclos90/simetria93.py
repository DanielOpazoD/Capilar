"""Ampliación con intervenciones simétricas. Excluye duplicados observables incompatibles."""

import numpy as np, sys
from evidencia90 import ROOT, CACHE, read, write, sha
from bancoRival import create


def clean(k):
    create(k, True)
    cfg = ROOT / f"r{k}/Banco.json"
    card = read(cfg)
    path = CACHE / str(k) / f"banco{k}.npz"
    with np.load(path) as f:
        out = dict(f)
    x = out["entrena_x"]
    y = out["entrena_label"]
    conflict = np.zeros(len(y), dtype=bool)
    index = {}
    for i, row in enumerate(x):
        a = row.tobytes()
        if a in index and y[i, 0] != y[index[a], 0]:
            conflict[i] = conflict[index[a]] = True
        index[a] = i
    retained = ~conflict
    idx = np.cumsum(retained) - 1
    for column in [80, 84]:
        target = y[:, column].astype(int)
        lost = conflict[target]
        y[lost, column] = np.flatnonzero(lost)
        y[lost, 82 if column == 80 else 85] = 0
        y[:, column] = idx[y[:, column].astype(int)]
    x = x[retained]
    y = y[retained]
    assert (y[:, 80] >= 0).all() and (y[:, 84] >= 0).all()
    assert (y[:, 0] == y[y[:, 80].astype(int), 0]).all()
    assert ((y[:, 0] != y[y[:, 84].astype(int), 0]) | (y[:, 85] == 0)).all()
    out["entrena_x"] = x
    out["entrena_label"] = y
    card["entrena"].update(
        profiles=len(y),
        additional=int(y[:, 83].sum()),
        cross=int(y[:, 0].sum()),
        links=int(y[:, 82].sum()),
        rivals=int(y[:, 85].sum()),
        contradictory=np.flatnonzero(conflict).tolist(),
    )
    np.savez_compressed(path, **out)
    card["sha"] = sha(path)
    write(cfg, card)
    print(card)


if __name__ == "__main__":
    clean(int(sys.argv[1]))
