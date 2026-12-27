"""Seleccionar un lector en desarrollo. Los cambios de reloj se comparan por separado."""

import numpy as np
from rutas276 import ROOT, PRIOR, read, DEV, write
from regla280 import decide
from regla274 import decide as old
from desarrollo279 import development
from reloj279 import times, fit
from calibrar262 import counts


def policies():
    base = dict(
        common=0,
        extra=3,
        extend=False,
        span=0.85,
        tail=0.09,
        support=0.12,
        margin=0.0,
        rise=0.035,
        net=0.65,
        seen=0.50,
    )
    return dict(
        protegida=base,
        estricta=dict(base, tail=0.075, support=0.095, margin=0.5, rise=0.05, net=0.8),
        flexible=dict(base, span=1.0, support=0.14, margin=-0.5, seen=0.40),
        ampliada=dict(base, extend=True),
        corroborada=dict(
            base, extend=True, span=0.65, net=0.80, support=0.10, tail=0.08, seen=0.60
        ),
    )


def train(m, x, pairs, v, shifts, choice=None, common=0, extra=3):
    a = m["a"]
    y = a["target"]
    allrows = np.ones(len(y), bool)
    slow = (y >= 6) & (y < 8)
    base = a["admitted"]
    prev, date, _, _ = old(**m, rule=read(PRIOR / "Regla274.json"))
    original, more = times(m, v, shifts)

    def report(mask, t):
        return dict(
            total=counts(mask, t, y, allrows),
            slow=counts(mask, t, y, slow),
            added=counts(mask & ~base, t, y, allrows),
            folds={str(k): counts(mask, t, y, slow & (a["g"] == k)) for k in DEV},
        )

    reference = {
        k: report(ok, t)
        for k, ok, t in [
            ("244", base, a["t"]),
            ("256", a["from256"], v["prior"]),
            ("274", prev, date),
        ]
    }
    clocks = [report(base, t) for t in original.T]
    for j, r in enumerate(clocks):
        print("clock", j, r["slow"])
    out = {}
    for label, policy in policies().items():
        rule = dict(policy, common=common, extra=extra)
        ok, t, tests, _ = decide(m, v, shifts, prev, rule)
        r = report(ok, t)
        out[label] = dict(
            rule=rule,
            **r,
            otherTimes=[counts(ok & ~base, u, y, allrows) for u in more.T],
            without={
                k: counts(
                    ~base
                    & np.logical_and.reduce([z for a, z in tests.items() if a != k]),
                    t,
                    y,
                    allrows,
                )
                for k in tests
            },
        )
        print(label, r["added"], r["slow"])
    if choice:
        write(
            ROOT / "Desarrollo280.json",
            dict(previous=reference, clocks=clocks, alternatives=out, selected=choice),
        )
        write(ROOT / "Regla280.json", out[choice]["rule"])
        np.savez(ROOT / "Reloj279.npz", **fit(a, x, pairs, allrows))
    return out


if __name__ == "__main__":
    import sys

    args = sys.argv[1:]
    train(
        *development(),
        **(
            dict(choice=args[0], common=int(args[1]), extra=int(args[2]))
            if args
            else {}
        ),
    )
