"""Datos y métricas exclusivamente de desarrollo."""

import numpy as np
from datos114 import CACHE, ROOT, DEV, HISTORY, read, write
import sys

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score
from r114.cruce import veto, evidence


def bundle(keys, nets):
    rows = []
    all_data = {}
    for key in keys:
        base = CACHE / "cache" / str(key)
        rr = read(base / "rows.json")
        for r in rr:
            if r["idx"] is not None:
                r["bank"] = key
                r["idx"] = len(rows)
                rows.append(r)
        for model in ["common", *nets]:
            with np.load(base / f"{model}.npz") as f:
                for j in f:
                    all_data.setdefault(model, {}).setdefault(j, []).append(f[j])
    assert len({r["key"] for r in rows}) == len(rows)
    data = {
        m: {k: np.concatenate(v) for k, v in block.items()}
        for m, block in all_data.items()
    }
    assert all(len(v) == len(rows) for b in data.values() for v in b.values())
    return rows, data


def metadata(rows):
    origin, anchor, graph = [
        [r[j] for r in rows] for j in ("origin", "anchor", "graph")
    ]
    start = np.array([r["onset"] for r in rows])
    return origin, anchor, graph, start


def stats(rows, ev):
    scores = [score(r, e) for r, e in zip(rows, ev)]
    err = [s["error"] for s in scores if s["valid"]]
    return dict(
        n=len(rows),
        positive=sum(bool(r["T"]) for r in rows),
        valid=len(err),
        hit=sum(e < 0.5 for e in err),
        mae=float(np.mean(err)) if err else None,
        fp=sum(s["fp"] for s in scores),
        new82=sum(
            s["fp"] and not score(r, r["origin"])["fp"] for r, s in zip(rows, scores)
        ),
        new85=sum(
            s["fp"] and not score(r, r["anchor"])["fp"] for r, s in zip(rows, scores)
        ),
    )


def check114():
    summary = {}
    for keys, name in [
        (DEV[:4], "recent"),
        (["deriva"], "drift"),
        (["estres"], "stress"),
        (HISTORY, "history"),
    ]:
        rows, data = bundle(keys, [110])
        origin, anchor, graph, _ = metadata(rows)
        mask = veto(origin, anchor, graph, data[110])
        ev = [None if m else x for x, m in zip(graph, mask)]
        result = {
            k: stats(rows, v)
            for k, v in [("82B", origin), ("85", anchor), ("110", graph), ("114", ev)]
        }
        summary[name] = result
        print(name, result["110"], result["114"], flush=True)
    write(ROOT / "r114/Desarrollo.json", summary)


if __name__ == "__main__":
    check114()
