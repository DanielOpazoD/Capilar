"""Verificación completa de disjunción con los manifiestos originales."""

from consenso234 import cases
from auditar import ARMS, history, W, prior

if __name__ == "__main__":
    before = history()
    for k, banks in ARMS.items():
        for label in banks:
            for r in prior.read(W / k / (label + ".json")):
                for known, field in zip(before, ("seed", "key", "sha"), strict=True):
                    known.add(r[field])
    n = 0
    for row, _ in cases():
        for known, field in zip(before, ("seed", "key", "sha"), strict=True):
            assert row[field] not in known
        n += 1
    assert n == 576
    print(n, "MP4 nuevos", list(map(len, before)))
