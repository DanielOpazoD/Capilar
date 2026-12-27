"""Métricas por mano. Reproducibles a partir de Lecturas.json sin leer perfiles."""

import numpy as np
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text())


def compare(r, k):
    e = r[k]
    valid = (
        e is not None and r["T"] is not None and e["at"] + 1e-7 >= r["start"] + r["T"]
    )
    fp = e is not None and not valid
    if e is not None:
        assert 0 < e["t90"] <= 10 and e["at"] >= e["onset"] >= 0
    return abs(e["t90"] - r["T"]) if valid else np.nan, fp


def summary(rows, key):
    errors, fp = zip(*(compare(r, key) for r in rows)) if rows else ([], [])
    e = np.array(errors)
    v = np.isfinite(e)
    pos = sum(r["T"] is not None for r in rows)
    false = [r["key"] for r, b in zip(rows, fp) if b]
    return dict(
        total=len(rows),
        positive=pos,
        controls=len(rows) - pos,
        valid=int(v.sum()),
        precision=float((e[v] < 0.5).mean()) if v.any() else None,
        hit=int((e < 0.5).sum()),
        coverage=float(v.sum() / pos) if pos else None,
        mae=float(e[v].mean()) if v.any() else None,
        large=int((e >= 1).sum()),
        early=sum(
            int(e[i] >= 0.5 and r[key]["t90"] < r["T"]) for i, r in enumerate(rows)
        ),
        fp=len(false),
        false=false,
    )


def resample(rows, k):
    rng = np.random.default_rng(184185)
    draws = np.zeros((30000, 2, 5))
    for label in ["173", "deriva", "estres"]:
        by = {}
        for r in rows:
            if r["bank"] != label:
                continue
            z = by.setdefault(r["seed"], np.zeros((2, 5)))
            for i, v in enumerate([k, "184"]):
                err, fp = compare(r, v)
                z[i] += [
                    r["T"] is not None,
                    np.isfinite(err),
                    err < 0.5,
                    err if np.isfinite(err) else 0,
                    err >= 1,
                ]
        h = np.stack(list(by.values()))
        w = rng.dirichlet(np.ones(len(h)), len(draws)) * len(h)
        draws += (w @ h.reshape(len(h), -1)).reshape(draws.shape)
    n, v, h, err, l = np.moveaxis(draws, -1, 0)
    diffs = {}
    for key, m in dict(
        coverage=v / n, hit=h / n, precision=h / v, mae=err / v, large=l / n
    ).items():
        d = m[:, 1] - m[:, 0]
        diffs[key] = dict(
            mean=float(d.mean()),
            interval=np.quantile(d, [0.025, 0.975]).tolist(),
            better=float((d < 0 if key in ("mae", "large") else d > 0).mean()),
        )
    diffs["joint"] = float(
        np.mean(
            (v[:, 1] > v[:, 0])
            & ((h / v)[:, 1] > (h / v)[:, 0])
            & ((err / v)[:, 1] <= (err / v)[:, 0])
            & (l[:, 1] <= l[:, 0])
        )
    )
    return diffs


KEYS = ["136", "166", "172", "178", "mediana", "180", "181", "182", "184"]


def report(rows, key):
    z = summary(rows, key)
    z["hands"] = len({r["seed"] for r in rows})
    z["measuredHands"] = len(
        {r["seed"] for r in rows if np.isfinite(compare(r, key)[0])}
    )
    return z


def table(rows):
    return {k: report(rows, k) for k in KEYS}


def compare_all(rows):
    assert (
        len(rows) == 1920
        and len({r["seed"] for r in rows}) == 240
        and len({r["key"] for r in rows}) == 1920
    )
    assert sum(r["T"] is not None for r in rows) == 864
    stress = [r for r in rows if r["bank"] == "estres"]
    base = [r for r in stress if r["contrast"] == 1]
    high = [r for r in stress if r["contrast"] > 1]
    assert len(base) == len(high) == 384
    sets = dict(
        total=rows,
        principal=[r for r in rows if r["bank"] == "173"],
        deriva=[r for r in rows if r["bank"] == "deriva"],
        estres=stress,
        base=base,
        alto=high,
    )
    allstats = {k: table(v) for k, v in sets.items()}
    old, new = allstats["total"]["178"], allstats["total"]["184"]
    checks = dict(
        noFalse=new["fp"] == 0,
        coverage=new["valid"] > old["valid"],
        hits=new["hit"] > old["hit"],
        precision=new["precision"] > old["precision"],
        error=new["mae"] <= old["mae"],
        large=new["large"] <= old["large"],
        slowHits=allstats["estres"]["184"]["hit"] >= allstats["estres"]["178"]["hit"],
        slowLarge=allstats["estres"]["184"]["large"]
        <= allstats["estres"]["178"]["large"],
    )
    common = [r for r in rows if r["178"] and r["184"]]
    more = [r for r in rows if not r["178"] and r["184"]]
    lost = [r for r in rows if r["178"] and not r["184"]]
    return dict(
        sets=allstats,
        requirements=checks,
        passMain=all(checks.values()),
        goal30=new["coverage"] >= 0.30,
        common={k: report(common, k) for k in ["178", "184"]},
        more=report(more, "184"),
        lost=report(lost, "178"),
        routes={
            k: report([r for r in rows if r["route"] == k], "184")
            for k in ["anterior", "óptica", "red"]
        },
        bayes=resample(rows, "178"),
    )


def paired(rows):
    assert len(rows) == 192 and len({r["seed"] for r in rows}) == 48
    for i in range(0, len(rows), 4):
        a, b, c, d = rows[i : i + 4]
        assert (
            a["T"] == c["T"]
            and b["T"] == d["T"] == None
            and a["seed"] == b["seed"] == c["seed"] == d["seed"]
        )
    stats = {
        name: {
            k: report([r for r in rows if (r["contrast"] > 1) == high], k)
            for k in ["178", "184"]
        }
        for name, high in [("base", False), ("alto", True)]
    }
    counts = {
        k: {
            f"{u}-{v}": sum(
                int(bool(r[k])) == u and int(bool(s[k])) == v
                for r, s in zip(rows[::4], rows[2::4])
            )
            for u in [0, 1]
            for v in [0, 1]
        }
        for k in ["178", "184"]
    }
    return dict(sets=stats, changes=counts, noFalse=report(rows, "184")["fp"] == 0)


if __name__ == "__main__":
    out = compare_all(read(ROOT / "Lecturas.json"))
    other = paired(read(ROOT / "Pares.json"))
    assert out == read(ROOT / "Resultado.json") and other == read(
        ROOT / "Contraste.json"
    )
    print(
        "Cumple criterios",
        out["passMain"] and other["noFalse"],
        "meta 30%",
        out["goal30"],
    )
