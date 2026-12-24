"""Relectura individual, incluidos los pares de películas con los mismos bytes."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from rutas490 import WORK, HERE


def sample():
    import banco490 as b

    rows = []
    for tag in ("examen", "replica", "extra"):
        for seed in b.GROUPS[tag]:
            if seed % 1000 in (1, 2):
                rows.extend(
                    r
                    for r in b.validate(seed)
                    if seed % 1000 == 1 or r["case"] == "llega"
                )
            elif seed in (31042018, 31042022, 31043006, 31043015, 31044010):
                rows.extend(
                    r
                    for r in b.validate(seed)
                    if r["crf"] == 28 and r["case"] != "nula"
                )
    return rows


def one(r):
    from lector490 import analyze
    from cuadros390 import reuse

    path = WORK / "banco/clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    with reuse():
        v = analyze(path)
    return dict(key=r["key"], sha=r["sha"], v=v)


def calculate():
    with ProcessPoolExecutor(2) as ex, (WORK / "individual.jsonl").open("w") as f:
        for i, record in enumerate(ex.map(one, sample()), 1):
            f.write(json.dumps(record, allow_nan=False) + "\n")
            f.flush()
            print(i, flush=True)


def check():
    rows = {
        r["key"]: r
        for r in map(
            json.loads, (HERE / "Evaluacion490.jsonl").read_text().splitlines()
        )
    }
    results = []
    for data in map(json.loads, (WORK / "individual.jsonl").read_text().splitlines()):
        r = rows[data["key"]]
        v = data["v"]
        assert r["sha"] == data["sha"]
        assert v["reason"] == r["reason"], (r["key"], v["reason"], r["reason"])
        delta = 0.0
        for k, m in [
            ("T90", "490"),
            ("prior", "478R"),
            ("previous", "484R"),
            ("fixed", "486"),
            ("tuned", "489T"),
        ]:
            a, b = v[k], r[m]
            assert bool(a) == bool(b) and (not a or a["side"] == b["side"])
            if a:
                delta = max(
                    delta, abs(a["at"] - b["at"]), abs((a["t"] or 0) - (b["t"] or 0))
                )
        net = max(
            abs(v["clock"][k] - r["clock"][k])
            for k in ("event", "before", "late", "end")
        )
        results.append(
            dict(key=r["key"], reason=v["reason"], T90=v["T90"], delta=delta, clock=net)
        )
    assert len({r["key"] for r in results}) == len(results) == 46
    max_time = max(r["delta"] for r in results)
    max_net = max(r["clock"] for r in results)
    assert max_time < 1e-4 and max_net < 1e-4, (max_time, max_net)
    d = dict(tested=len(results), maxTime=max_time, maxClock=max_net, cases=results)
    (HERE / "Paridad490.json").write_text(
        json.dumps(d, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(len(results), max_time, max_net)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verificar", action="store_true")
    if not p.parse_args().verificar:
        calculate()
    check()
