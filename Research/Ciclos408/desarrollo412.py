"""Exploración restringida a bancos históricos de 400 y 406, ambos abiertos."""

import csv
import json
import sys

import numpy as np

from datos408 import HERE, V, W
from metricas412 import READERS, REFS, mark, summarize


def prep():
    import banco406
    from datos402 import expand, observations

    blocks = [np.load(V / "features.npy", mmap_mode="r")[8744:]]
    for tag in banco406.GROUPS:
        z = banco406.profiles(tag)
        blocks.append(expand(observations(z, banco406.inputs(tag)), z))
    x = np.concatenate(blocks)
    assert x.shape == (1920, 38, 124)
    np.save(W / "screen.npy", x)


def calibrate():
    import torch
    from datos402 import split
    from informacion405 import context

    from inferir408 import FILE, raw
    from inferir408 import calibrate as fitting
    from inferir408 import summarize as stats
    from rival411 import score
    from verificar408 import verify

    torch.set_num_threads(1)
    verify()
    rows = json.loads((V / "previos.json").read_text())
    idx = np.load(V / "calibra.npy")
    assert all(split(i, int(rows[i]["seed"])) == "calibra" and i < 8744 for i in idx)
    logits = raw(np.load(V / "features.npy", mmap_mode="r")[idx])
    calibration = fitting(logits, [rows[i] for i in idx], np.arange(len(idx)))
    FILE.write_text(json.dumps(calibration, indent=2) + "\n")
    print(
        "Temperaturas", calibration["timing"], calibration["near"], calibration["side"]
    )
    x = np.load(W / "screen.npy")
    new = stats(raw(x), calibration, True)
    rivals = score(x)
    q = context(x)
    data = []
    from desarrollo406 import cases
    from motor406 import policy

    for i, (r, w, prev, c) in enumerate(cases(True)):
        if i < 1800:
            continue
        out = policy(w, r["m"], r["f"], prev, c)[0]
        data.append(
            [r["T"], r["m"], r["f"], r["start"], r["seed"], out, prev["conjunto"]]
        )
    assert len(data) == 960
    with (HERE.parent / "Ciclos402/Evaluacion406.csv").open() as stream:
        for r, s in zip(csv.DictReader(stream), banco_rows(), strict=True):
            assert r["sha"] == s["sha"] and r["key"] == s["key"]
            out = {}
            for k in (*REFS[:-1], "final"):
                out[k] = (
                    None
                    if not r[k + "_side"]
                    else {
                        "side": int(r[k + "_side"]),
                        "at": float(r[k + "_at"]),
                        "t": float(r[k + "_t"]) if r[k + "_t"] else None,
                    }
                )
            prev = {k[9:]: float(v) for k, v in r.items() if k.startswith("conjunto_")}
            data.append(
                [
                    s["T"],
                    s["m"],
                    {"drop_min": float(r["drop_min"])},
                    s["start"],
                    s["seed"],
                    out,
                    prev,
                ]
            )
    with (W / "screen.jsonl").open("w") as stream:
        for row, a, b, c in zip(data, new, rivals, q, strict=True):
            stream.write(json.dumps([*row, c, a, float(b)], allow_nan=False) + "\n")


def banco_rows():
    from banco406 import read

    return read()


def trials():
    from motor412 import policy

    with (W / "screen.jsonl").open() as f:
        for line in f:
            t, m, fields, start, seed, prior, prev, q, new, rival = json.loads(line)
            out, reason, audit = policy(prior, m, fields, prev, q, new, rival)
            row = {
                "T": t,
                "seed": seed,
                "start": start,
                "valid": m["valid"],
                "decision": reason,
                **audit,
            }
            for k in READERS:
                v = out[k]
                for j in ("side", "at", "t"):
                    row[k + "_" + j] = str(v[j]) if v and v[j] is not None else ""
            row["stats"] = {k: mark(row, k) for k in READERS}
            yield row


def main():
    rows = list(trials())
    assert len(rows) == 1920
    report = {}
    for label, subset in [("400", rows[:960]), ("406", rows[960:])]:
        z = summarize(subset)
        report[label] = z
        for k in [
            "anterior",
            "referencia",
            "prev406",
            "final",
            "sinRival",
            "sinTiempo",
        ]:
            a, b = z["target"][k], z["all"][k]
            print(
                label,
                k,
                a["valid"],
                a["joint"],
                round(a["mae"] or 0, 3),
                b["long"],
                b["under"],
                b["over"],
                b["fp"],
                b["useful"],
            )
        print(z["changes"]["all"]["prev406"])
    (HERE / "Desarrollo412.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "prep" in sys.argv:
        prep()
    if "fit" in sys.argv:
        calibrate()
    if "eval" in sys.argv:
        main()
