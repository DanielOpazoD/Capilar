"""Abrir el banco solo tras comprobar huellas del candidato y de cada observación."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor

from banco390 import GROUPS, ROOT, inputs, profiles, read, verify_identity
from lector394 import HERE, analyze, digest, verify
from metricas394 import READERS
from metricas394 import main as report
from motor394 import evaluate, neural


def record(r, f, before, last, extras):
    from inferencia374 import legacy

    old, e, why, rev = legacy(r)
    out, decision, prior = evaluate(old, r["m"], r["p"], e, f, before, last, extras)
    item = {
        k: r.get(k)
        for k in (
            "key",
            "seed",
            "sha",
            "start",
            "T",
            "tag",
            "band",
            "family",
            "case",
            "light",
            "limit",
            "crf",
            "glove",
            "motion",
        )
    }
    item.update(
        reason=prior,
        legacy=why,
        revision=rev,
        decision=decision,
        valid=int(r["m"]["valid"]),
        origin=r["m"]["start"],
        previa_event=before["conjunto"]["event"],
    )
    item.update({k: v for k, v in f.items() if not isinstance(v, dict)})
    for key, w in extras.items():
        item.update(
            {
                key + "_" + field: val
                for field, val in w.items()
                if field not in ("d", "density", "trace", "trajectory")
            }
        )
    item.update({k: e[k] for k in ("low8", "upper", "strong", "pmin", "pmax")})
    for key in READERS:
        value = out[key]
        for field in ("side", "t", "at"):
            item[key + "_" + field] = value[field] if value else None
    candidate = extras["conjunto"]
    fit = candidate["trajectory"]
    item.update(
        {
            "fit_" + k: v
            for k, v in fit.items()
            if k not in ("density", "fit", "stalled", "mix")
        }
    )
    item["ultima_event"] = last["conjunto"]["event"]
    curves = {
        "target": r["latent"],
        "prior": last["conjunto"]["d"],
        "multi": candidate["d"],
        "trace": candidate["trace"],
        "density": fit["density"],
        "fit": fit["fit"],
        "stalled": fit["stalled"],
    }
    return item, curves, out["final"]


def worker_init():
    import cv2
    import torch

    torch.set_num_threads(1)
    cv2.setNumThreads(1)


def check(item):
    r, v = item
    path = ROOT / "clips" / (r["key"] + ".mp4")
    assert digest(path) == r["sha"]
    out, _ = analyze(path)
    assert bool(out) == bool(v), r["key"]
    diff = 0.0
    if out:
        assert out["side"] == v["side"] and (v["t"] is None) == (out["t"] is None)
        diff = max(abs(out["at"] - v["at"]), abs((out["t"] or 0) - (v["t"] or 0)))
    assert diff < 1e-4
    return {"key": r["key"], "delta": diff}


def run():
    verify()
    verify_identity()
    worker_init()
    from inferencia374 import batch

    rows = []
    curves = {}
    tests = []
    for tag in GROUPS:
        x = inputs(tag)
        z = profiles(tag)
        rr = read(tag)
        seen = set()
        b, u, a = neural(z, x)
        for r, f, before, last, extra, start, clock in zip(
            rr,
            batch(x),
            b,
            u,
            a,
            z["start"],
            x["std"][1][:, 0],
            strict=True,
        ):
            assert (
                abs(start - r["m"]["start"]) < 1e-4
                and abs(clock - r["m"]["clock"]) < 1e-4
            )
            item, line, v = record(r, f, before, last, extra)
            curves[r["key"]] = line
            rows.append(item)
            why = item["decision"]
            if (
                why not in seen
                or item["anterior_side"] != item["final_side"]
                or item["ultima_side"] != item["final_side"]
                or len(rows) % 60 == 0
                or item["sha"].startswith("6a4081e52f26a12c")
            ):
                tests.append((item, v))
            seen.add(why)
        print(tag, len(rr), flush=True)
    verify()
    with (HERE / "Evaluacion394.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (HERE / "Curvas394.json").write_text(
        json.dumps(curves, allow_nan=False, separators=(",", ":")) + "\n"
    )
    print(report()["gate"], len(tests), flush=True)
    with ProcessPoolExecutor(4, initializer=worker_init) as pool:
        checks = list(pool.map(check, tests))
    (HERE / "Paridad394.json").write_text(json.dumps(checks, indent=2) + "\n")
    print("Relecturas", len(checks), flush=True)


if __name__ == "__main__":
    run()
