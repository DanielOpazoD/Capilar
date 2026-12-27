"""Selección entre campañas 149/155/161 y calibración separada en 167."""

import sys
import numpy as np
from rutas282 import ROOT, T, write
from desarrollo285 import inputs
from regla285 import assess, clocks, calibrate, intervals
from calibrar262 import counts
from reticula264 import labels


def policies():
    base = dict(
        policy="mixta",
        light=1.5,
        conf=0.70,
        cross=0.94,
        clock=6,
        uncertainty=0.52,
        span=1.0,
        ceiling=0.09,
        margin=-0.6,
    )
    return dict(
        estrecha=dict(base, policy="doble"),
        anterior=dict(base, policy="256"),
        mixta=base,
        confirmada=dict(base, margin=0.0, conf=0.85, ceiling=0.08),
        ambos=dict(base, policy="regional"),
        ampliada=dict(base, light=1.0),
        conservadora=dict(
            base,
            policy="mixta",
            light=1.5,
            conf=0.8,
            margin=-0.25,
            cross=0.97,
            span=0.85,
            uncertainty=0.48,
        ),
    )


def development(m, v, n, d, z, hands):
    a = m["a"]
    y = a["target"]
    train = a["g"] != 167
    slow = train & (y >= 6) & (y < 8)
    old = a["admitted"]
    truth = labels("dev")
    out = {}
    options = clocks(m, v, d, z)
    for name, rule in policies().items():
        mask, t, tests, ev = assess(m, v, n, d, z, rule)
        add = mask & ~old
        out[name] = dict(
            rule=rule,
            total=counts(mask, t, y, train),
            slow=counts(mask, t, y, slow),
            extra=counts(add, t, y, train),
            extraSlow=counts(add, t, y, slow),
            hands=len(np.unique(hands[train & add])),
            byClock=[counts(add, u, y, train) for u in options.T],
            byCampaign={
                str(k): counts(add, t, y, a["g"] == k) for k in [149, 155, 161]
            },
            omit={
                k: counts(
                    ~old
                    & np.logical_and.reduce([f for l, f in tests.items() if l != k]),
                    t,
                    y,
                    train,
                )
                for k in tests
            },
        )
        print(name, out[name]["extra"], out[name]["extraSlow"], out[name]["hands"])
    active = old & (a["late"] > 0.8) & (a["t"] > 5.75) & (a["t"] < 8)
    baseline = a["t"]
    alternatives = [np.where(active, t, baseline) for t in options.T]
    for h in [d["adjust"][:, 1] - baseline, d["adjust"][:, 1] - d["last"]]:
        alternatives.append(
            np.where(active, baseline + 0.3 * h.clip(-0.5, 0.5), baseline)
        )
    stored = [counts(old, t, y, slow) for t in alternatives]
    print("244 y dos ajustes de nivel", stored[0], stored[-2:])

    def color(mask):
        return dict(
            n=int(mask.sum()),
            **{
                k: dict(
                    tail=float(
                        abs((d[k][mask, -6:] - truth[mask, -6:]).mean(1)).mean()
                    ),
                    mae=float(abs(d[k][mask, 20:] - truth[mask, 20:]).mean()),
                )
                for k in ["fused", "corrected"]
            },
        )

    return dict(
        choices=out,
        common=stored,
        quality={
            "slow": color(slow),
            "prior": color(slow & old),
            "controls": color(train & ~np.isfinite(y) & (a["late"] > 0.8)),
        },
    )


def calibration(data, choice, clock):
    m, v, n, d, z, hands = data
    a = m["a"]
    use = a["g"] == 167
    y = a["target"]
    rule = dict(policies()[choice], clock=clock)
    mask, t, _, ev = assess(m, v, n, d, z, rule)
    late = t >= 5.75
    valid = mask & use & np.isfinite(y)
    result = {
        "late": calibrate(t, y, ev[:, 2], hands, valid & late),
        "other": calibrate(t, y, np.ones(len(t)), hands, valid & ~late),
    }
    lo, hi = intervals(t, ev[:, 2], result)
    result["calibration"] = dict(
        within=int(((lo <= y) & (hi >= y) & valid).sum()),
        valid=int(valid.sum()),
        extra=counts(mask & ~a["admitted"], t, y, use),
        all=counts(mask, t, y, use),
    )
    print("intervalos", result)
    write(ROOT / "Regla285.json", rule)
    write(ROOT / "Intervalos285.json", result)


if __name__ == "__main__":
    import pickle

    if len(sys.argv) == 1:
        data = inputs(True)
        with open(T / "dev.pkl", "wb") as f:
            pickle.dump(data, f)
        write(ROOT / "Desarrollo285.json", development(*data))
    else:
        with open(T / "dev.pkl", "rb") as f:
            data = pickle.load(f)
        calibration(data, sys.argv[1], int(sys.argv[2]))
