"""Contrastar inferencia individual desde MP4 y procesamiento por lotes."""

import json
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from datos476 import WORK, HERE
from banco478 import ROOT, GROUPS, validate


def one(job):
    from cuadros390 import reuse
    from lector478 import analyze

    key, proof = job
    video = ROOT / "clips" / (key + ".mp4")
    assert sha256(video.read_bytes()).hexdigest() == proof
    with reuse():
        out = analyze(video)
    return dict(key=key, out=out)


def run(preview=False):
    jobs = []
    for tag in ["examen", "replica"]:
        for seed in list(GROUPS[tag])[:2]:
            for row in validate(seed):
                if seed == GROUPS[tag].start or row["case"] == "llega":
                    jobs.append((row["key"], row["sha"]))
    if preview:
        with ProcessPoolExecutor(2) as pool:
            tmp = WORK / "prefijo.json"
            result = []
            for item in pool.map(one, jobs):
                result.append(item)
                print(len(result), flush=True)
        tmp.write_text(json.dumps(result, allow_nan=False))
        return
    rows = [
        json.loads(v) for v in (HERE / "Evaluacion478.jsonl").read_text().splitlines()
    ]
    extras = [r for r in rows if r["478"] and not r["472R"]][:6]
    extras.extend([r for r in rows if not r["valid"]][:3])
    extras.extend(r for r in rows if sum(x["sha"] == r["sha"] for x in rows) > 1)
    jobs = list(dict.fromkeys(jobs + [(r["key"], r["sha"]) for r in extras]))
    tmp = WORK / "prefijo.json"
    answers = json.loads(tmp.read_text()) if "--continuar" in sys.argv else []
    if answers:
        assert [a["key"] for a in answers] == [key for key, sha in jobs[: len(answers)]]
        jobs = jobs[len(answers) :]
    with ProcessPoolExecutor(3) as pool:
        for item in pool.map(one, jobs):
            answers.append(item)
            print(len(answers), flush=True)
    (WORK / "single.json").write_text(json.dumps(answers, allow_nan=False))


def check():
    pred = json.loads((WORK / "single.json").read_text())
    truth = {
        r["key"]: r
        for r in map(
            json.loads, (HERE / "Evaluacion478.jsonl").read_text().splitlines()
        )
    }
    errors = []
    emitted = 0
    for x in pred:
        obs = x["out"]
        row = truth[x["key"]]
        if not row["valid"]:
            assert obs["T90"] is None and row["478"] is None
            continue
        assert abs(obs["compression"] - row["opt"]) < 1e-6
        assert abs(obs["ambiguity"] - row["deep"]["ambiguity"]) < 1e-4
        for k in ["score", "correction", "scatter"]:
            assert abs((obs["center"][k] or 0) - (row["center"][k] or 0)) < 1e-4
        for k in ["end", "strength", "score"]:
            assert (
                abs((obs["center"]["rest"][k] or 0) - (row["center"]["rest"][k] or 0))
                < 1e-4
            )
        for a, b in [
            ("regional", "time"),
            ("surface", "score"),
            ("spatial", "late"),
            ("hidden", "score"),
            ("long", "event"),
            ("contact", "score"),
        ]:
            assert abs((obs[a][b] or 0) - (row[a][b] or 0)) < 1e-4
        for code, k in [
            ("448", "previous"),
            ("454", "prior454"),
            ("460", "prior460"),
            ("460R", "revision460"),
            ("466", "prior466"),
            ("466S", "prior466S"),
            ("472R", "prior472R"),
            ("478", "T90"),
        ]:
            a, b = obs[k], row[code]
            assert bool(a) == bool(b) and (not a or a["side"] == b["side"])
            if a:
                emitted += int(code == "478")
                errors.append(max(abs((a[k] or 0) - (b[k] or 0)) for k in ("t", "at")))
    assert len(pred) >= 24 and max(errors, default=0) < 1e-4
    (HERE / "Paridad478.json").write_text(
        json.dumps(
            dict(
                tested=len(pred),
                emitted478=emitted,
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
        run("--inicio" in sys.argv)
