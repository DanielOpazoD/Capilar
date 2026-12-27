"""Diagnóstico posterior sin elegir cortes ni volver a fechar los rechazos."""

import json
from verificar143 import OUT, read, suffix


def score(r):
    return r["diagnostic"]["margin"]


def check():
    banks = {k: read(f"Lecturas{v}.json") for k, v in suffix.items()}
    rows = sum(banks.values(), [])
    candidates = [r for r in rows if (r.get("diagnostic") or {}).get("persistent")]
    assert all(bool(r["event"]) == (score(r) > 0) for r in candidates)
    assert sum(bool(r["event"]) for r in rows) == sum(
        bool(r["event"]) for r in candidates
    )
    controls = [r for r in candidates if r["T"] is None]
    blocked = [r for r in controls if not r["event"]]
    shared = [r for r in controls if r["event"]]
    assert len(shared) == 1 and all(
        shared[0][method] for method in ["origin", "base", "prev", "last"]
    )

    def overlap(group, ref):
        # Si se admitiera el caso, se admitiría también algún control
        # con una puntuación igual o superior mediante cualquier umbral común.
        return [
            r["key"] for r in group if any(score(c) >= score(r) for c in ref)
        ]

    def count(group, ref):
        keys = overlap(group, ref)
        return dict(
            n=len(group),
            hands=len({r["seed"] for r in group}),
            outranked=len(keys),
            controls=len(ref),
            keys=keys,
        )

    data = {}
    for k, source in banks.items():
        seeds = {r["seed"] for r in source}
        passed = [r for r in candidates if r["seed"] in seeds and r["T"] is not None]
        lost = [r for r in passed if not r["event"]]
        admitted = [r for r in passed if r["event"]]
        old = [r for r in lost if r["last"]]
        hits = [r for r in old if abs(r["last"]["t90"] - r["T"]) < 0.5]
        data[k] = dict(
            admittedVsShared=count(admitted, shared),
            rejectedVsBlocked=count(lost, blocked),
            lost136VsBlocked=count(old, blocked),
            lostHits136VsBlocked=count(hits, blocked),
            lostHits136VsSameBank=count(hits, [r for r in blocked if r["seed"] in seeds]),
        )
    return data


if __name__ == "__main__":
    data = check()
    for bank, values in data.items():
        print(bank, {k: (v["outranked"],v["n"]) for k,v in values.items()})
    (OUT / "Orden.json").write_text(json.dumps(data, indent=1) + "\n")
