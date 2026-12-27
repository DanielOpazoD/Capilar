"""Conservar las decisiones anteriores y extraer observaciones por toma."""

import json
import sys
import numpy as np
from datos448 import WORK


def prior(z, x, rr):
    from datos402 import observations, expand
    from motor436 import neural
    from evaluar436 import record
    from motor442 import signals, decide
    from inferencia374 import batch

    history = neural(z, x)
    old = []
    rows = []
    for blocks in zip(rr, batch(x), *history, strict=True):
        item, _, primary = record(*blocks)
        old.append(
            {j: item["prev430_" + j] for j in ("side", "t", "at")}
            if item["prev430_side"]
            else None
        )
        rows.append((item, primary))
    new = signals(z, x, history[-3], old, history[-1])
    result = []
    for r, (item, primary), prev, b, extras, sig in zip(
        rr, rows, old, history[-3], history[-1], new, strict=True
    ):
        assert item["key"] == r["key"]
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
        selected = {
            k: item[k]
            for k in (
                "key",
                "T",
                "start",
                "seed",
                "sha",
                "case",
                "family",
                "limit",
                "contrast",
                "motion",
                "light",
                "crf",
                "glove",
                "band",
                "origin",
                "valid",
                "loss417",
                "shared423",
                "cross433",
                "lost434",
                "time435",
                "late435",
                "before435",
                "cross432",
                "event430",
                "anterior_side",
                "anterior_t",
                "anterior_at",
            )
        }
        selected.update(
            neighbor=r.get("neighbor"),
            pair=r.get("pair"),
            quality=r["m"]["quality"],
            why442=reason,
            **{
                k: audit[k]
                for k in (
                    "cross438",
                    "late438",
                    "margin438",
                    "time438",
                    "shortTime438",
                    "time441",
                    "cross441",
                    "confidence441",
                )
            },
        )
        selected.update(
            {
                k: b["conjunto"][k]
                for k in (
                    "median",
                    "before",
                    "gapEnd",
                    "zoneSD",
                    "zoneVote",
                    "anchorSD",
                    "spread",
                    "p8",
                    "slopeEnd",
                    "gap8",
                )
            }
        )
        selected.update(
            {k: out[k] for k in ["final", "temporal", "sinObservador", "prev436r"]}
        )
        result.append(selected)
    return result, expand(observations(z, x), z)


def prepare(bank, tag):
    import banco436r, banco442, banco444

    b = {"436R": banco436r, "442": banco442, "444": banco444}[bank]
    rr = b.read(tag)
    z = b.profiles(tag)
    x = b.inputs(tag)
    rows, arr = prior(z, x, rr)
    file = WORK / (bank + tag)
    np.save(file, arr)
    file.with_suffix(".json").write_text(
        json.dumps(rows, allow_nan=False, default=lambda x: x.item())
    )
    print(bank, tag, len(rows), flush=True)


if __name__ == "__main__":
    from evaluar442 import worker_init
    from lector442 import verify

    worker_init()
    verify()
    for tag in sys.argv[2:]:
        prepare(sys.argv[1], tag)
