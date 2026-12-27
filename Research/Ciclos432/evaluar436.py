"""Abrir el banco solo tras comprobar huellas del candidato y de cada observación."""

import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from banco436 import GROUPS, ROOT, inputs, profiles, read, verify_identity
from lector436 import HERE, analyze, digest, verify
from metricas436 import READERS
from metricas436 import main as report
from motor436 import evaluate, neural


def record(
    r,
    f,
    before,
    last,
    extras,
    prev,
    sup,
    prev406,
    context,
    prev412,
    rival,
    prev418,
    loss,
    prev424,
    shared,
    new,
    fixed,
    extra436,
):
    from inferencia374 import legacy

    old, e, why, rev = legacy(r)
    out, decision, prior, audit = evaluate(
        old,
        r["m"],
        r["p"],
        e,
        f,
        before,
        last,
        extras,
        prev,
        sup,
        prev406,
        context,
        prev412,
        rival,
        prev418,
        loss,
        prev424,
        shared,
        new,
        fixed,
        extra436,
    )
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
            "contrast",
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
    item["legacy_clock"] = item["clock"]
    item.update(context)
    item["priorMedian"] = prev406["conjunto"]["median"]
    item["median412"] = prev412["conjunto"]["median"]
    item["median418"] = prev418["conjunto"]["median"]
    item["median424"] = prev424["conjunto"]["median"]
    item["event424"] = prev424["conjunto"]["event"]
    item.update(audit)
    item["qsupport"], item["qzones"] = sup
    for key, w in new.items():
        item.update(
            {
                key + "_" + field: val
                for field, val in w.items()
                if field
                not in ("d", "zones", "gapTrace", "density", "trace", "trajectory")
            }
        )
    item.update({k: e[k] for k in ("low8", "upper", "strong", "pmin", "pmax")})
    for key in READERS:
        value = out[key]
        for field in ("side", "t", "at"):
            item[key + "_" + field] = value[field] if value else None
    candidate = new["conjunto"]
    fit = extras["conjunto"]["trajectory"]
    item.update(
        {
            "fit_" + k: v
            for k, v in fit.items()
            if k not in ("density", "fit", "stalled", "mix")
        }
    )
    item["v388_event"] = last["conjunto"]["event"]
    item["referencia_event"] = prev["conjunto"]["event"]
    item["ultima_event"] = extras["conjunto"]["event"]
    curves = {
        "target": r["latent"],
        "zones": candidate["zones"],
        "prior": prev424["conjunto"]["d"],
        "gapTrace": candidate["gapTrace"],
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
        for p in json.loads((HERE / "Pixeles436b.json").read_text())["pairs"]
        if p["sameMovie"]
        for k in ("key", "control")
    }
    for tag in GROUPS:
        x = inputs(tag)
        z = profiles(tag)
        rr = read(tag)
        seen = set()
        (
            b,
            u,
            a,
            prior,
            support,
            prior406,
            contexts,
            p412,
            rivals,
            p418,
            losses,
            p424,
            sharedScores,
            preds,
            fixedScores,
            extras436,
        ) = neural(z, x)
        for (
            r,
            f,
            before,
            last,
            extra,
            prev,
            sup,
            prev406,
            context,
            prev412,
            rival,
            prev418,
            loss,
            prev424,
            shared,
            new,
            fixed,
            extra436,
            start,
            clock,
        ) in zip(
            rr,
            batch(x),
            b,
            u,
            a,
            prior,
            support,
            prior406,
            contexts,
            p412,
            rivals,
            p418,
            losses,
            p424,
            sharedScores,
            preds,
            fixedScores,
            extras436,
            z["start"],
            x["std"][1][:, 0],
            strict=True,
        ):
            assert (
                abs(start - r["m"]["start"]) < 1e-4
                and abs(clock - r["m"]["clock"]) < 1e-4
            )
            item, line, v = record(
                r,
                f,
                before,
                last,
                extra,
                prev,
                sup,
                prev406,
                context,
                prev412,
                rival,
                prev418,
                loss,
                prev424,
                shared,
                new,
                fixed,
                extra436,
            )
            curves[r["key"]] = line
            rows.append(item)
            why = item["decision"]
            if (
                why not in seen
                or item["anterior_side"] != item["final_side"]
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
    with (HERE / "Evaluacion436.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (HERE / "Curvas436.json").write_text(
        json.dumps(curves, allow_nan=False, separators=(",", ":")) + "\n"
    )
    print(report()["gate"], len(tests), flush=True)
    with ProcessPoolExecutor(8, initializer=worker_init) as pool:
        checks = []
        for value in pool.map(check, tests):
            checks.append(value)
            if len(checks) % 40 == 0:
                print("Paridad", len(checks), len(tests), flush=True)
    (HERE / "Paridad436.json").write_text(json.dumps(checks, indent=2) + "\n")
    print("Relecturas", len(checks), flush=True)


if __name__ == "__main__":
    run()
