"""Evaluación congelada. Los indicadores físicos y barajados no deciden el resultado."""

import csv
import json

from banco366 import HERE
from controles368 import controls
from explorar368 import output, read, split
from intermedio368 import verify_cache
from lector370 import verify
from perfiles366 import NEWNAMES, TAGS, ready
from politica369 import MODES, predict


def score(r):
    return predict(r["old"], r["m"], r["p"], r["simple"], r["pares"])


def record(r, source, aux, curves):
    out, e, reason = score(r)
    item = {
        k: r.get(k)
        for k in (
            "key",
            "sha",
            "seed",
            "T",
            "case",
            "limit",
            "start",
            "family",
            "band",
            "light",
            "motion",
            "crf",
            "glove",
            "sibling",
        )
    }
    item.update(
        group=source,
        tag=r["tag"],
        reason=reason,
        tracking=r["m"]["valid"],
        origin=r["m"]["start"],
        **e,
    )
    if aux is not None:
        item.update(aux["physics"])
        height = dict(
            target=r["latent"],
            **r["est"],
            shuffled=aux["shuffled"],
            masked=aux["masked"],
        )
        curves[r["key"]] = height
        for k, x in height.items():
            item["final_" + k] = float(sum(x[-3:]) / 3)
        item.update(
            final_fusion=0.6 * item["final_simple"] + 0.4 * item["final_pares"],
            score355=aux["prior"],
            tc355=r["m"]["clock"],
            tcCo=r["pares"]["mean"],
            tcSi=r["simple"]["mean"],
        )
    for mode in MODES:
        for k in ("side", "t", "at"):
            item[mode + "_" + k] = out[mode][k] if out[mode] else None
    return item


def main():
    verify()
    cases = []
    curves = {}
    for tag in NEWNAMES:
        ready(output(tag))
        verify_cache(tag)
        aux = controls(tag)
        rr = read(tag)
        cases.extend(record(r, tag, aux[r["key"]], curves) for r in rr)
        print(tag, len(rr), flush=True)
    for tag in TAGS:
        verify_cache(tag)
    train, dev, hist = split(read(*TAGS))
    for name, rr in zip(
        ("ajuste", "seleccion", "historico"), (train, dev, hist), strict=True
    ):
        cases.extend(record(r, name, None, curves) for r in rr)
        print(name, len(rr), flush=True)
    verify()
    assert len(cases) == 4744 and len(curves) == 840
    assert len({r["key"] for r in cases}) == len(cases)
    for k in ("seed", "sha"):
        assert not ({r[k] for r in cases[:840]} & {r[k] for r in cases[840:]})
    (HERE / "Curvas370.json").write_text(
        json.dumps(curves, separators=(",", ":"), allow_nan=False) + "\n"
    )
    with (HERE / "Evaluacion370.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cases[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(cases)


if __name__ == "__main__":
    main()
