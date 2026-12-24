"""Abrir el banco solo tras comprobar huellas del candidato y de cada observación."""

import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from evaluar436 import record
from motor436 import neural

from banco442 import GROUPS, ROOT, inputs, profiles, read, verify_identity
from lector442 import HERE, analyze, digest, verify
from metricas442 import main as report
from motor442 import decide, signals


def worker_init():
    import cv2
    import torch

    torch.set_num_threads(1)
    cv2.setNumThreads(1)


def check(item):
    r, v = item
    path = ROOT / "clips" / (r["key"] + ".mp4")
    assert digest(path) == r["sha"]
    from cuadros390 import reuse

    with reuse():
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
    hashes = Counter(r["sha"] for r in read())
    duplicates = {
        p[k]
        for p in json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]
        if p["sameMovie"]
        for k in ("key", "control")
    }
    for tag in GROUPS:
        x = inputs(tag)
        z = profiles(tag)
        rr = read(tag)
        seen = set()
        history = neural(z, x)
        from trayectorias438 import curves as forecast

        paths = iter(forecast(z, x))
        allrows, old = [], []
        for blocks in zip(rr, batch(x), *history, strict=True):
            item, line, primary = record(*blocks)
            old.append(
                {j: item["prev430_" + j] for j in ("side", "t", "at")}
                if item["prev430_side"]
                else None
            )
            allrows.append((item, line, primary))
        new = signals(z, x, history[-3], old, history[-1])
        for r, (item, line, primary), prev, b, extras, sig, start, clock in zip(
            rr,
            allrows,
            old,
            history[-3],
            history[-1],
            new,
            z["start"],
            x["std"][1][:, 0],
            strict=True,
        ):
            assert (
                abs(start - r["m"]["start"]) < 1e-4
                and abs(clock - r["m"]["clock"]) < 1e-4
            )
            out, reason, audit = decide(
                prev,
                primary,
                r["m"],
                b["conjunto"],
                extras,
                item["shared423"],
                item["loss417"],
                sig,
            )
            item["reason436"] = item["decision"]
            item.update(audit, decision=reason)
            for k, v in out.items():
                for field in ("side", "t", "at"):
                    item[k + "_" + field] = v[field] if v else None
            v = out["final"]
            line.update(next(paths))
            curves[r["key"]] = line
            rows.append(item)
            why = item["decision"]
            if (
                why not in seen
                or item["anterior_side"] != item["final_side"]
                or item["prev436r_side"] != item["final_side"]
                or item["prev436_side"] != item["final_side"]
                or item["prev430_side"] != item["final_side"]
                or item["prev424_side"] != item["final_side"]
                or item["prev418_side"] != item["final_side"]
                or item["prev412_side"] != item["final_side"]
                or item["prev406_side"] != item["final_side"]
                or bool(item["final_side"])
                or len(rows) % 60 == 0
                or hashes[item["sha"]] > 1
                or item["key"] in duplicates
                or item["referencia_side"] != item["final_side"]
            ):
                tests.append((item, v))
            seen.add(why)
        print(tag, len(rr), flush=True)
    verify()
    with (HERE / "Evaluacion442.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (HERE / "Curvas442.json").write_text(
        json.dumps(curves, allow_nan=False, separators=(",", ":")) + "\n"
    )
    print(report()["gate"], len(tests), flush=True)
    with ProcessPoolExecutor(8, initializer=worker_init) as pool:
        checks = []
        for value in pool.map(check, tests):
            checks.append(value)
            if len(checks) % 40 == 0:
                print("Paridad", len(checks), len(tests), flush=True)
    (HERE / "Paridad442.json").write_text(json.dumps(checks, indent=2) + "\n")
    print("Relecturas", len(checks), flush=True)


if __name__ == "__main__":
    run()
