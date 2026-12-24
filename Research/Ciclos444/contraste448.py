"""Relectura de la misma secuencia RGB a menor compresión y comprobaciones de paridad."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import json
import os
from datos448 import WORK, HERE


def one(job):
    from cuadros390 import reuse
    from lector448 import analyze

    kind, name, hashcode = job
    video = WORK / kind / "clips" / (name + ".mp4")
    assert sha256(video.read_bytes()).hexdigest() == hashcode
    with reuse():
        result = analyze(video)["T90"]
    return kind, name, result


def main():
    rows = [
        json.loads(s) for s in (HERE / "Evaluacion448.jsonl").read_text().splitlines()
    ]
    coded = {
        r["key"]: r
        for path in (WORK / "codec444").glob("31*.json")
        for r in json.loads(path.read_text())
    }
    assert set(coded) == {
        r["key"] for r in rows if r["crf"] == 28 and r["case"] != "nula"
    }
    jobs = [
        ("banco", r["key"], r["sha"])
        for i, r in enumerate(rows)
        if r["448"] or r["442"] or not i % 20
    ]
    jobs += [("codec444", key, r["sha18"]) for key, r in coded.items()]
    assert len(coded) == 128
    with ProcessPoolExecutor(int(os.environ.get("CAP_WORKERS", "6"))) as pool:
        data = []
        for i, info in enumerate(pool.map(one, jobs)):
            data.append(info)
            if not i % 20:
                print(i, len(jobs), flush=True)
    out = {(k, n): v for k, n, v in data}
    seen = []
    delta = []
    for r in rows:
        key = r["key"]
        if ("banco", key) in out:
            x, y = out["banco", key], r["448"]
            assert bool(x) == bool(y) and (not x or x["side"] == y["side"]), key
            seen.append(key)
            if x:
                delta.append(max(abs((x[k] or 0) - (y[k] or 0)) for k in ("at", "t")))
        if key in coded:
            assert coded[key]["sha28"] == r["sha"]
            r["less"] = out["codec444", key]
    assert max(delta) < 1e-4
    from metricas448 import summary, mark

    report = dict(checks=len(seen), maximum=max(delta))
    for group, sub in [
        ("all", [r for r in rows if "less" in r]),
        ("slow", [r for r in rows if "less" in r and 6 <= (r["T"] or 0) < 8]),
    ]:
        rr = [dict(r, **{"442": r["448"]}) for r in sub]
        report[group] = {"crf28": summary(rr, "448"), "crf18": summary(rr, "less")}
    report["pairs"] = [
        dict(key=r["key"], sha18=coded[r["key"]]["sha18"], alternative=r["less"])
        for r in rows
        if "less" in r
    ]
    (HERE / "Contraste448.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(report["checks"], report["maximum"])


if __name__ == "__main__":
    main()
