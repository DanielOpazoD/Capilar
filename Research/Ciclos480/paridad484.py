"""Comparar MP4 individuales con la ruta de lotes, incluidos archivos idénticos."""

import json, sys
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from datos483 import WORK, HERE
from banco484 import ROOT, GROUPS, validate


def one(job):
    from cuadros390 import reuse
    from lector484 import analyze

    key, proof = job
    video = ROOT / "clips" / (key + ".mp4")
    assert sha256(video.read_bytes()).hexdigest() == proof
    with reuse():
        out = analyze(video)
    return dict(key=key, out=out)


def read():
    return {
        r["key"]: r
        for r in map(
            json.loads, (HERE / "Evaluacion484.jsonl").read_text().splitlines()
        )
    }


def run(first):
    jobs = []
    for tag in ["examen", "replica"]:
        for seed in list(GROUPS[tag])[:2]:
            for r in validate(seed):
                if seed == GROUPS[tag].start or r["case"] == "llega":
                    jobs.append((r["key"], r["sha"]))
    target = WORK / "individual.json"
    if not first:
        rows = read()
        plus = [r for r in rows.values() if r["484"] and not r["478R"]][:8]
        plus += [r for r in rows.values() if r["478R"] and r["478R"] != r["484"]][:5]
        plus += [
            r
            for r in rows.values()
            if sum(v["sha"] == r["sha"] for v in rows.values()) > 1
        ]
        jobs = list(dict.fromkeys(jobs + [(r["key"], r["sha"]) for r in plus]))
    results = json.loads(target.read_text()) if target.exists() else []
    assert [key for key, _ in jobs[: len(results)]] == [j["key"] for j in results]
    with ProcessPoolExecutor(3) as pool:
        for entry in pool.map(one, jobs[len(results) :]):
            results.append(entry)
            target.write_text(json.dumps(results, allow_nan=False))
            print(len(results), flush=True)
    if not first:
        check()


def check():
    rows = read()
    results = json.loads((WORK / "individual.json").read_text())
    errors = []
    slim = []
    for x in results:
        out = x["out"]
        r = rows[x["key"]]
        assert r["reason"] == out["reason"], (x["key"], r["reason"], out["reason"])
        for key, name in [("T90", "484"), ("prior", "478R")]:
            a, b = out[key], r[name]
            assert bool(a) == bool(b) and (not a or a["side"] == b["side"])
            if a:
                errors.append(max(abs((a[k] or 0) - (b[k] or 0)) for k in ("at", "t")))
        for k, j in [
            ("trajectory", "score"),
            ("recenter", "shift"),
            ("occlusion", "time"),
            ("boundary", "event"),
            ("boundary", "late"),
        ]:
            assert abs((out[k][j] or 0) - (r[k][j] or 0)) < 1e-4, (r["key"], k, j)
        slim.append(dict(key=r["key"], T90=out["T90"], reason=out["reason"]))
    assert len(slim) >= 24 and max(errors, default=0) < 1e-4
    (HERE / "Paridad484.json").write_text(
        json.dumps(
            dict(
                tested=len(slim),
                emitted=sum(bool(r["T90"]) for r in slim),
                maximum=max(errors, default=None),
                cases=slim,
            ),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    run("--inicio" in sys.argv)
