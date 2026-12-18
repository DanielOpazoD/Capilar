"""Intentar refutar los supuestos del selector. No interviene en la decisión."""

import numpy as np
from capas66 import save

from bancos75 import HERE, NEW  # isort: skip
from base74 import DEV
from politica75 import verify

from evaluar75 import evaluate


def paired(rows):
    a = [r for r in rows if r["name"] in ("examen", "replica")]
    order = []
    for i in range(0, len(a), 6):
        for j in (i, i + 2):
            p, n = a[j : j + 2]
            assert (
                p["T"]
                and n["case"] == "parada"
                and n["T"] is None
                and p["seed"] == n["seed"]
            )
            order.append((p, n))

    def count(pairs):
        both = [(p, n) for p, n in pairs if p["d"] and n["d"]]

        def ranking(k, s):
            z = [p[k][s] - n[k][s] for p, n in both]
            return dict(
                ordered=sum(x > 0 for x in z),
                tied=sum(x == 0 for x in z),
                inverted=sum(x < 0 for x in z),
                medianGap=float(np.median(z)) if z else None,
            )

        return dict(
            total=len(pairs),
            observable=len(both),
            previous=ranking("x", "evidence"),
            specialists=ranking("d", "vote"),
            wrongTwin=sum(bool(n["new"]) for _, n in pairs),
        )

    return dict(
        all=count(order),
        added=count([(p, n) for p, n in order if p["new"] and not p["event"]]),
        slow=count([(p, n) for p, n in order if p["T"] >= 6]),
    )


def test(rows):
    # Todos los perfiles observables, incluidas detenciones y retos de luz.
    def subset(cases):
        def agree(r):
            z = r["d"]["kinetic"]
            return (
                z["prediction"] is not None
                and z["observed"] is not None
                and z["at"] < z["observed"]
                and abs(z["prediction"] - z["observed"]) < 0.5
            )

        found = [r for r in cases if agree(r)]
        motion = [
            r
            for r in found
            if r["d"]["kinetic"]["velocity"] >= 0.2
            and r["d"]["kinetic"]["velocity"] >= r["d"]["kinetic"]["prior"]
        ]
        return dict(
            n=len(cases),
            agree=len(found),
            steady=len(motion),
            emitted=sum(bool(r["new"]) for r in found),
        )

    out = {}
    for k in ("all", "ordinary", "early", "late"):
        which = {"temprana": "early", "reto": "late"}
        a = [
            r
            for r in rows
            if r["d"] and (k == "all" or which.get(r["name"], "ordinary") == k)
        ]
        out[k] = dict(
            yes=subset([r for r in a if r["T"]]),
            no=subset([r for r in a if not r["T"]]),
        )
    return out


if __name__ == "__main__":
    verify()
    dev = sum([evaluate(g) for g in DEV], [])
    new = sum([evaluate(g) for g in NEW], [])
    save(
        HERE / "Contrastes.json",
        dict(development=test(dev), examination=test(new), ranking=paired(new)),
    )
