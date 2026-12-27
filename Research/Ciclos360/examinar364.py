"""Evaluar el lector sellado. Las etiquetas se añaden después de la predicción."""

import csv
import json
import sys

import numpy as np
from politica357 import config
from preparar355 import combine, raw, ready
from tejido343 import load

from banco360 import HERE, SETS, B
from experto361 import CAL, DEV, HISTORY, MODEL, table
from lector364 import verify
from perfil361 import features
from politica363 import policies

FIELDS = [
    "key",
    "sha",
    "seed",
    "family",
    "band",
    "slot",
    "light",
    "motion",
    "case",
    "start",
    "T",
    "limit",
    "crf",
    "glove",
]
OBS = "valid eligible start optical signal t clock directA snr speed rank coherence before8 after8 crossMargin worstDrop d8 end lateRange step still span diff support".replace(
    "directA", "directa"
).split()


def attach(r, bank, cfg, model):
    m = r["m"]
    outputs, p, reason = policies(r["base"], m, r["visual"], model, cfg)
    record = {k: r.get(k) for k in FIELDS}
    record.update(bank=bank, reason=reason, **p)
    record.update({"m_" + k: m[k] for k in OBS})
    for mode, v in outputs.items():
        if "old" in r and mode in ("base", "mezcla", "revision"):
            assert r["old"][mode] == v
        for field in ("t", "side", "at"):
            record[mode + "_" + field] = v[field] if v else None
    return record


def write(name, rr):
    path = HERE / (name + "364.csv")
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rr[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rr)
    tmp.replace(path)
    print(name, len(rr), flush=True)


def evaluate(tag, model, cfg):
    rr = []
    for seed in SETS[tag]:
        path = B / "meta" / f"{seed}.json"
        ready(path)
        rr.extend(json.loads(path.read_text()))
    visual = B / ("calidad_" + tag + ".json")
    ready(visual)
    q = json.loads(visual.read_text())
    assert len(q) == len(rr)
    z = []
    for r in rr:
        key = r["key"]
        fp = B / "fotos" / (key + ".json")
        ready(fp)
        a = load(fp, r["sha"])
        z.append(raw(a) if a else None)
        src = B / "base" / (key + ".json")
        ready(src)
        saved = json.loads(src.read_text())
        assert saved["sha"] == r["sha"] == q[key]["sha"]
        v = saved["base"]
        r.update(
            visual=q[key]["x"],
            base={"t": v["t90"], "at": v["at"], "side": saved["side"]} if v else None,
        )
    inputs = combine(z)
    values, curves = features(inputs)
    traces = {}
    decisions = []
    for i, (r, m) in enumerate(zip(rr, values, strict=True)):
        r["m"] = m
        decisions.append(attach(r, tag, cfg, model))
        if m["valid"]:
            traces[r["key"]] = {
                "target": r["latent"],
                "estimated": curves[i].astype(float).round(6).tolist(),
                "exterior": (inputs["ref"][i, :, :3] @ np.array([-1, 0.74, 0.26]))
                .round(5)
                .tolist(),
            }
    verify()
    (HERE / (tag.capitalize() + "Curvas364.json")).write_text(
        json.dumps(traces, separators=(",", ":"), allow_nan=False) + "\n"
    )
    write(tag.capitalize(), decisions)


def main(tags):
    verify()
    cfg = config()
    model = json.loads(MODEL.read_text())
    for tag in tags:
        if tag == "previo":
            write(
                "Previo",
                [
                    attach(r, r["group"], cfg, model)
                    for r in table(*DEV, *CAL, *HISTORY)
                ],
            )
        else:
            evaluate(tag, model, cfg)
    verify()


if __name__ == "__main__":
    main(sys.argv[1:] or ["previo", *SETS])
