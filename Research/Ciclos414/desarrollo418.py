"""Exploración restringida a bancos históricos de 400, 406 y 412, ambos abiertos."""

import csv
import json
import sys

import numpy as np

from datos414 import HERE, V, W, Y
from metricas418 import READERS, REFS, mark, summarize


def prep():
    import banco412
    from datos402 import expand, observations
    from informacion405 import context
    from motor412 import policy

    from perdida417 import score

    blocks = [np.load(W / "screen.npy")]
    for tag in banco412.GROUPS:
        z = banco412.profiles(tag)
        blocks.append(expand(observations(z, banco412.inputs(tag)), z))
    x = np.concatenate(blocks)
    assert x.shape == (2880, 38, 124)
    np.save(Y / "screen.npy", x)
    data = []
    with (W / "screen.jsonl").open() as f:
        for line in f:
            t, m, fields, start, seed, w, prev, q, new, rival = json.loads(line)
            out = policy(w, m, fields, prev, q, new, rival)[0]
            data.append([t, m, start, seed, out, new["conjunto"], q, rival])
    with (HERE.parent / "Ciclos408/Evaluacion412.csv").open() as stream:
        for r, s, q in zip(
            csv.DictReader(stream), banco412.read(), context(x[1920:]), strict=True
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
                [s["T"], s["m"], s["start"], s["seed"], out, prev, q, float(r["rival"])]
            )
    with (Y / "dev.jsonl").open("w") as stream:
        for row, loss in zip(data, score(x), strict=True):
            stream.write(json.dumps([*row, float(loss)], allow_nan=False) + "\n")
    print("Desarrollo", len(data))


def calibrate():
    import torch
    from datos402 import split

    from inferir414 import FILE, raw
    from inferir414 import calibrate as fitting
    from inferir414 import summarize as stats
    from verificar414 import verify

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
    x = np.load(Y / "screen.npy")
    new = stats(raw(x), calibration, True)
    with (Y / "dev.jsonl").open() as f, (Y / "screen.jsonl").open("w") as stream:
        for line, a in zip(f, new, strict=True):
            stream.write(json.dumps([*json.loads(line), a], allow_nan=False) + "\n")


def trials():
    from motor418 import policy

    with (Y / "screen.jsonl").open() as f:
        for line in f:
            t, m, start, seed, prior, prev, q, rival, loss, new = json.loads(line)
            out, reason, audit = policy(prior, m, prev, q, new, rival, loss)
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
    assert len(rows) == 2880
    report = {}
    for label, subset in [
        ("400", rows[:960]),
        ("406", rows[960:1920]),
        ("412", rows[1920:]),
    ]:
        z = summarize(subset)
        report[label] = z
        for k in [
            "anterior",
            "referencia",
            "prev412",
            "final",
            "sinPerdida",
            "sinResiduo",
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
        print(z["changes"]["all"]["prev412"])
    (HERE / "Desarrollo418.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "prep" in sys.argv:
        prep()
    if "fit" in sys.argv:
        calibrate()
    if "eval" in sys.argv:
        main()
