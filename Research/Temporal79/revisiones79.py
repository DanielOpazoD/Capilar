"""Experimento secundario de precisión que conserva la primera emisión y la abstención."""

import numpy as np
from evaluar61 import score, stats
from evaluar75 import interval
from experto79 import vote
from datos79 import DEV, CAL, EXAM, bank, HERE
from examen79 import save, verify


def revision(r, v, weight):
    e = r["prior"]
    if e is None or e["t90"] < 5.8:
        return e
    candidate = v[0] + r["q"]["start"] - e["onset"]
    if abs(candidate - e["t90"]) > 1.5 or v[5] > 0.6 or v[2] < 5.5:
        return e
    return dict(
        e,
        t90=float((1 - weight) * e["t90"] + weight * candidate),
        reviewAt=max(e["at"], r["q"]["start"] + 9.9),
    )


def assess(groups):
    rows, x, p = bank(groups)
    v = vote(x, p)
    report = {}
    for mode, w in (("original", 0.0), ("mitad", 0.5)):
        vals = []
        for r, k in zip(rows, v, strict=True):
            if not r["prior"] or r["prior"]["t90"] < 5.8:
                continue
            new = revision(r, k, w)
            a, b = score(r, r["prior"]), score(r, new)
            assert a["fp"] == b["fp"]
            vals.append(
                dict(
                    group=r["group"],
                    seed=r["seed"],
                    T=r["T"],
                    changed=new != r["prior"],
                    **{"74B": a, "75": b},
                )
            )
        r = stats([(i, i["75"]) for i in vals])
        report[mode] = dict(
            metrics=r,
            changed=sum(i["changed"] for i in vals),
            gained=sum(i["75"]["hit"] and not i["74B"]["hit"] for i in vals),
            lost=sum(i["74B"]["hit"] and not i["75"]["hit"] for i in vals),
        )
    return report


if __name__ == "__main__":
    verify()
    save("Revision.json", dict(development=assess(DEV + CAL), exam=assess((EXAM,))))
