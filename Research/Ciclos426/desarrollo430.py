"""Comprobar rendimiento en bancos históricos. 406 y 412 participaron en el ajuste neuronal."""

import csv
import json
import sys

import numpy as np

from datos426 import HERE, ZZ, V, Z
from metricas430 import READERS, mark, summarize


def prep():
    from metricas424 import REFS
    from motor424 import policy

    with (ZZ / "dev.jsonl").open("w") as dst:
        for bank, path in ((0, Z / "screen.jsonl"), (1, ZZ / "extra424.jsonl")):
            with path.open() as f:
                for line in f:
                    t, m, start, seed, w, prev, q, rival, loss, a, c = json.loads(line)
                    out = policy(w, m, prev, q, a, rival, loss, c)[0]
                    prior = {k: out[k] for k in (*REFS, "final")}
                    dst.write(
                        json.dumps(
                            [
                                t,
                                m,
                                start,
                                seed,
                                prior,
                                prev,
                                q,
                                a["conjunto"],
                                rival,
                                loss,
                                c,
                            ],
                            allow_nan=False,
                        )
                        + "\n"
                    )
    rows = list(map(json.loads, (ZZ / "dev.jsonl").open()))
    assert len(rows) == 4800
    with (HERE.parent / "Ciclos420/Evaluacion424.csv").open() as f:
        for r, s in zip(csv.DictReader(f), rows[-960:], strict=True):
            out = s[4]["final"]
            assert bool(out) == bool(r["final_side"])
            if out:
                assert out["side"] == int(r["final_side"])
                assert abs((out["t"] or 0) - float(r["final_t"] or 0)) < 1e-5


def calibrate():
    import torch
    from datos402 import split

    from inferir426 import FILE, complete, raw
    from inferir426 import calibrate as fitting
    from verificar426 import verify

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
    del rows, logits
    x = np.load(ZZ / "screen.npy", mmap_mode="c")
    with (ZZ / "red.jsonl").open("w") as stream:
        for offset in range(0, len(x), 512):
            batch = x[offset : offset + 512]
            for a in complete(batch, calibration, True):
                stream.write(json.dumps(a, allow_nan=False) + "\n")
            stream.flush()
            print("Histórico", offset + len(batch), flush=True)


def combine():
    import ancla426

    rows = list(map(json.loads, (ZZ / "dev.jsonl").open()))
    fixed = ancla426.predict(np.load(ZZ / "screen.npy"), [r[5] for r in rows])
    with (ZZ / "red.jsonl").open() as f, (ZZ / "screen.jsonl").open("w") as stream:
        for row, a, t in zip(rows, f, fixed, strict=True):
            stream.write(
                json.dumps([*row, json.loads(a), float(t)], allow_nan=False) + "\n"
            )


def trials():
    from motor430 import policy

    with (ZZ / "screen.jsonl").open() as f:
        for line in f:
            t, m, start, seed, prior, prev, q, a, rival, loss, c, new, fixed = (
                json.loads(line)
            )
            out, reason, audit = policy(
                prior, m, prev, q, a, rival, loss, c, new, fixed
            )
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
    assert len(rows) == 4800
    report = {}
    for label, subset in [
        ("400", rows[:960]),
        ("406", rows[960:1920]),
        ("412", rows[1920:2880]),
        ("418", rows[2880:3840]),
        ("424", rows[3840:]),
    ]:
        z = summarize(subset)
        report[label] = z
        for k in [
            "anterior",
            "referencia",
            "prev418",
            "prev424",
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
        print(z["changes"]["all"]["prev424"])
    (HERE / "Desarrollo430.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "prep" in sys.argv:
        prep()
    if "fit" in sys.argv:
        calibrate()
    if "combine" in sys.argv:
        combine()
    if "eval" in sys.argv:
        main()
