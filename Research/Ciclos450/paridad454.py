"""Contrastar inferencia individual desde MP4 y procesamiento por lotes."""

import json
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from datos452 import WORK, HERE
from banco454 import ROOT, GROUPS, validate


def one(job):
    from cuadros390 import reuse
    from lector454 import analyze

    key, proof = job
    video = ROOT / "clips" / (key + ".mp4")
    assert sha256(video.read_bytes()).hexdigest() == proof
    with reuse():
        out = analyze(video)
    return dict(key=key, out=out)


def run():
    jobs = []
    for tag in ["examen", "replica"]:
        for seed in list(GROUPS[tag])[:2]:
            for row in validate(seed):
                if seed == GROUPS[tag].start or row["case"] == "llega":
                    jobs.append((row["key"], row["sha"]))
    with ProcessPoolExecutor(3) as pool:
        answers = []
        for item in pool.map(one, jobs):
            answers.append(item)
            print(len(answers), flush=True)
    (WORK / "single.json").write_text(json.dumps(answers, allow_nan=False))


def check():
    pred = json.loads((WORK / "single.json").read_text())
    truth = {
        r["key"]: r
        for r in map(
            json.loads, (HERE / "Evaluacion454.jsonl").read_text().splitlines()
        )
    }
    errors = []
    emitted = 0
    for x in pred:
        obs = x["out"]
        row = truth[x["key"]]
        assert abs(obs["compression"] - row["opt"]) < 1e-6
        for code, k in [("448", "previous"), ("454", "T90")]:
            a, b = obs[k], row[code]
            assert bool(a) == bool(b) and (not a or a["side"] == b["side"])
            if a:
                emitted += int(code == "454")
                errors.append(max(abs((a[k] or 0) - (b[k] or 0)) for k in ("t", "at")))
    assert len(pred) == 24 and max(errors, default=0) < 1e-4
    (HERE / "Paridad454.json").write_text(
        json.dumps(
            dict(
                tested=len(pred),
                emitted454=emitted,
                maximum=max(errors, default=None),
                cases=pred,
            ),
            allow_nan=False,
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    import sys

    if "--verificar" in sys.argv:
        check()
    else:
        run()
