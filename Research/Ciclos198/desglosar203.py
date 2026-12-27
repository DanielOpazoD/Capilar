"""Contrastes descriptivos en las mismas manos, sin volver a elegir la política."""

from comparar203 import read, ROOT, compare
from collections import Counter
import numpy as np
import json


def quantile(z):
    return np.quantile(z, [0.025, 0.975]).tolist()


def temporal(p):
    # Resumen de la fecha condicionada a que haya recuperación.
    w = np.asarray(p)[:, :38].clip(1e-10)
    w = w / w.sum(1, keepdims=True)
    c = w.cumsum(1)
    k = (c < 0.5).sum(1)
    j = np.arange(len(k))
    return 0.5 + 0.25 * (k + (0.5 - c[j, k]) / w[j, k])


def intervals(rows):
    group = [r for r in rows if "predictions" in r]
    seed = np.array([r["seed"] for r in group])
    unique = np.unique(seed)
    t = np.array([np.inf if r["T"] is None else r["T"] for r in group])
    valid = np.isfinite(t)
    p = np.array([r["predictions"] for r in group])
    err = np.column_stack([abs(temporal(a) - t) for a in p.transpose(1, 0, 2)])
    br = (1 - p[:, :, 38] - valid[:, None]) ** 2
    w = np.random.default_rng(202091).dirichlet(np.ones(len(unique)), 30000)
    out = {}
    for name, val, keep in [("time", err, valid), ("brier", br, np.ones(len(t), bool))]:
        sums = np.stack([val[(seed == s) & keep].sum(0) for s in unique])
        n = np.array([((seed == s) & keep).sum() for s in unique])
        a, b, c, d = (w @ sums / (w @ n)[:, None]).T
        out[name] = dict(
            zones=quantile((b - a + d - c) / 2), mixture=quantile((c - a + d - b) / 2)
        )
    return out


def causal(rows):
    joint = [r for r in rows if "hazard" in r and "hzPrefix" in r]
    actual = np.array([np.inf if r["T"] is None else r["T"] for r in joint])
    positive = np.isfinite(actual)
    out = dict(
        common=len(joint),
        valid=int(positive.sum()),
        prefixProfiles=sum("hzPrefix" in r for r in rows),
    )
    for key in ("hazard", "hzPrefix"):
        q = np.array([r[key] for r in joint])
        assert np.isfinite(q).all() and np.allclose(q.sum(1), 1, atol=1e-5)
        e = temporal(q[positive]) - actual[positive]
        out[key] = dict(
            mae=float(abs(e).mean()),
            bias=float(e.mean()),
            hit=int((abs(e) < 0.5).sum()),
            brier=float(((1 - q[:, 38] - positive) ** 2).mean()),
        )
    issue = [r for r in rows if r["prefijo"]]
    out["controls"] = sum(r["T"] is None for r in issue)
    out["premature"] = sum(
        r["T"] is not None and compare(r, "prefijo")[1] for r in issue
    )
    return out


def paired(rows):
    rows = [r for r in rows if r["T"] is not None and "predictions" in r]
    dates = temporal(np.array([r["predictions"] for r in rows]).mean(1))
    by = {}
    for r, date in zip(rows, dates):
        by.setdefault(r["seed"], {})[r["law"]] = date
    delta = np.array(
        [d["gompertz"] - d["lognormal"] for d in by.values() if len(d) == 2]
    )
    return dict(
        n=len(delta),
        mae=float(abs(delta).mean()),
        mean=float(delta.mean()),
        gaps=int((abs(delta) >= 0.5).sum()),
    )


def verify():
    rows, more, reg, prior = [
        read(ROOT / (k + ".json"))
        for k in ["Lecturas", "Transferencia", "Regresion", "Historico"]
    ]
    repeats = read(ROOT / "Relectura.json")
    required = {r["key"] for r in rows if bool(r["190"]) != bool(r["202"])}
    assert required <= {r["key"] for r in repeats}
    assert max(r["maxDelta"] for r in repeats) < 0.001
    old = ROOT.parent / "Ciclos192" / "Lecturas.json"
    if old.exists():
        previous = read(old)
        for row, r in zip(prior, previous, strict=True):
            assert row["key"] == r["key"]
            for k in ["178", "182", "190", "196", "sinCurvas"]:
                assert bool(row[k]) == bool(r[k])
                if row[k]:
                    assert abs(row[k]["t90"] - r[k]["t90"]) < 0.001
    slow = [r for r in rows if r["bank"] == "estres"]
    changes = []
    for r in rows:
        a, b = compare(r, "190")[0], compare(r, "202")[0]
        if (
            (a < 0.5) != (b < 0.5)
            or (np.isfinite(b) and b >= 1)
            or (r["202"] and compare(r, "202")[1])
        ):
            changes.append(
                dict(
                    key=r["key"],
                    bank=r["bank"],
                    seed=r["seed"],
                    route=r["route202"],
                    T=r["T"],
                    prior=(r["190"] or {}).get("t90"),
                    now=(r["202"] or {}).get("t90"),
                )
            )
    results = dict(
        repeated=len(repeats),
        losses=sum(r["idx"] is None for r in rows),
        slow=intervals(slow),
        transfer=intervals(more),
        registration=causal(more),
        shapes=paired(more),
        routes=dict(Counter(r["route202"] for r in rows if r["T"] is not None)),
        changes=changes,
    )
    target = ROOT / "Diagnostico.json"
    if target.exists():
        assert read(target) == results
    else:
        target.write_text(
            json.dumps(results, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    print({k: v for k, v in results.items() if k != "changes"})


if __name__ == "__main__":
    verify()
