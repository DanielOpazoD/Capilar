"""Exploración restringida a bancos históricos de 400, 406, 412 y 418, todos abiertos."""

import csv
import json
import sys

import numpy as np

from datos420 import HERE, V, Y, Z
from metricas424 import READERS, REFS, mark, summarize


def prep():
    import banco418
    from datos402 import expand, observations
    from informacion405 import context
    from motor418 import policy

    blocks = [np.load(Y / "screen.npy")]
    for tag in banco418.GROUPS:
        z = banco418.profiles(tag)
        blocks.append(expand(observations(z, banco418.inputs(tag)), z))
    x = np.concatenate(blocks)
    assert x.shape == (3840, 38, 124)
    np.save(Z / "screen.npy", x)
    data = []
    with (Y / "screen.jsonl").open() as f:
        for line in f:
            t, m, start, seed, w, prev, q, rival, loss, new = json.loads(line)
            out = policy(w, m, prev, q, new, rival, loss)[0]
            data.append([t, m, start, seed, out, new["conjunto"], q, rival, loss])
    with (HERE.parent / "Ciclos414/Evaluacion418.csv").open() as stream:
        for r, s, q in zip(
            csv.DictReader(stream), banco418.read(), context(x[2880:]), strict=True
        ):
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
                    s["start"],
                    s["seed"],
                    out,
                    prev,
                    q,
                    float(r["rival"]),
                    float(r["loss417"]),
                ]
            )
    with (Z / "dev.jsonl").open("w") as stream:
        for row in data:
            stream.write(json.dumps(row, allow_nan=False) + "\n")
    print("Desarrollo", len(data))


def calibrate():
    import torch
    from datos402 import split

    from inferir420 import FILE, complete, raw
    from inferir420 import calibrate as fitting
    from verificar420 import verify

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
    x = np.load(Z / "screen.npy")
    from compartido423 import score

    scores = score(x)
    new = complete(x, calibration, True)
    with (Z / "dev.jsonl").open() as f, (Z / "screen.jsonl").open("w") as stream:
        for line, a, c in zip(f, new, scores, strict=True):
            stream.write(
                json.dumps([*json.loads(line), a, float(c)], allow_nan=False) + "\n"
            )


def trials():
    from motor424 import policy

    with (Z / "screen.jsonl").open() as f:
        for line in f:
            t, m, start, seed, prior, prev, q, rival, loss, new, c = json.loads(line)
            out, reason, audit = policy(prior, m, prev, q, new, rival, loss, c)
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
    assert len(rows) == 3840
    report = {}
    for label, subset in [
        ("400", rows[:960]),
        ("406", rows[960:1920]),
        ("412", rows[1920:2880]),
        ("418", rows[2880:]),
    ]:
        z = summarize(subset)
        report[label] = z
        for k in [
            "anterior",
            "referencia",
            "prev418",
            "final",
            "sinExperto",
            "sinAncla",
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
        print(z["changes"]["all"]["prev418"])
    (HERE / "Desarrollo424.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "prep" in sys.argv:
        prep()
    if "fit" in sys.argv:
        calibrate()
    if "eval" in sys.argv:
        main()
