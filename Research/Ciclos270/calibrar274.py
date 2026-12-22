"""Alternativas de desarrollo. La selección no consulta el examen ni el archivo."""

from rutas270 import ROOT, DEV, write
from calibrar262 import counts
from evidencia274 import development
from regla274 import decide
from reloj274 import fit, dates
import numpy as np


def alternatives():
    base = dict(
        extra=1,
        common=2,
        contrast=1.20,
        margin=0.0,
        cap=0.11,
        minimum=0.55,
        support=0.65,
    )
    return dict(
        inicial=base,
        corroborada=dict(base, contrast=1.5, support=0.75),
        limitada=dict(base, contrast=1.5, cap=0.10, minimum=0.65),
        acuerdo=dict(base, contrast=1.0, support=0.80, cap=0.10),
        anterior=dict(base, contrast=1.25, support=1.0),
        amplia=dict(
            base, contrast=0.90, minimum=0.45, margin=-0.1, cap=0.12, support=0.6
        ),
    )


def train(bundle, x, pairs, name=None, common=2, extra=1):
    a = bundle["a"]
    y = a["target"]
    allrows = np.ones(len(y), bool)
    slow = (y >= 6) & (y < 8)
    prior = a["admitted"]
    prev, more = dates(a, *[bundle[k] for k in ["d", "z", "dt", "net", "shift"]])
    clock = {}
    for j, t in enumerate(prev.T):
        t = np.where(a["late"] > 0.8, t, a["t"])
        r = counts(prior, t, y, slow)
        clock[str(j)] = dict(
            slow=r,
            total=counts(prior, t, y, allrows),
            folds={str(k): counts(prior, t, y, slow & (a["g"] == k)) for k in DEV},
        )
        print("Previo", j, r)
    result = {}
    for label, raw in alternatives().items():
        rule = dict(raw, common=common, extra=extra)
        ok, t, tests, scores = decide(**bundle, rule=rule)
        add = ok & ~prior
        report = dict(
            rule=rule,
            slow=counts(ok, t, y, slow),
            total=counts(ok, t, y, allrows),
            extra=counts(add, t, y, allrows),
            timeOptions=[counts(add, u, y, allrows) for u in more.T],
            byCampaign={str(k): counts(add, t, y, a["g"] == k) for k in DEV},
            without={
                key: counts(
                    ~prior
                    & np.logical_and.reduce([v for k, v in tests.items() if k != key]),
                    t,
                    y,
                    allrows,
                )
                for key in tests
            },
        )
        result[label] = report
        print(label, report["slow"], report["extra"])
    if name:
        np.savez(ROOT / "Reloj274.npz", **fit(a, x, allrows, pairs))
        write(
            ROOT / "Desarrollo274.json",
            dict(common=clock, policies=result, selected=name),
        )
        write(ROOT / "Regla274.json", result[name]["rule"])
    return result


if __name__ == "__main__":
    import sys

    args = sys.argv[1:]
    train(
        *development(),
        **(dict(name=args[0], common=int(args[1]), extra=int(args[2])) if args else {}),
    )
