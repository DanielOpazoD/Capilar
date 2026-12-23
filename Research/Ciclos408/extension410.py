"""Control de regresiones en los 9.704 archivos de desarrollo previos a 406."""

import json

import numpy as np

from datos408 import HERE, V, W
from metricas412 import compare, mark, tally


def export():
    import torch

    from inferir408 import FILE, raw, summarize
    from rival411 import score

    torch.set_num_threads(1)
    x = np.load(V / "features.npy", mmap_mode="r")
    cal = json.loads(FILE.read_text())
    with (W / "extended.jsonl").open("w") as f:
        for j in range(0, len(x), 256):
            z = x[j : j + 256].copy()
            rival = score(z)
            pred = summarize(raw(z), cal, True)
            for p, r in zip(pred, rival, strict=True):
                f.write(json.dumps([p["conjunto"], float(r)], allow_nan=False) + "\n")


def run():
    from desarrollo406 import cases
    from motor406 import policy

    from politica412 import decide

    rows = []
    with (W / "extended.jsonl").open() as f:
        for (r, w, n, q), line in zip(cases(), f, strict=True):
            prior = policy(w, r["m"], r["f"], n, q)[0]
            a, rival = json.loads(line)
            k = "prev406"
            prior[k] = prior["final"]
            prior["final"] = decide(prior, r["m"], r["f"], n["conjunto"], q, a, rival)[
                0
            ]
            row = {"seed": r["seed"], "T": r["T"], "start": r["start"], "stats": {}}
            for key in ["base", "anterior", "referencia", "prev406", "final"]:
                v = prior[key]
                for field in ("side", "at", "t"):
                    row[key + "_" + field] = (
                        str(v[field]) if v and v[field] is not None else ""
                    )
                row["stats"][key] = mark(row, key)
            rows.append(row)
    assert len(rows) == 9704
    report = {}
    for label, rr in [
        ("rapidos", [r for r in rows if 0 < float(r["T"] or 0) < 6]),
        ("lentos", [r for r in rows if 6 <= float(r["T"] or 0) < 8]),
        ("todo", rows),
    ]:
        report[label] = {
            key: tally(rr, key)
            for key in ["anterior", "referencia", "prev406", "final"]
        }
        report[label]["changes"] = compare(rr, "final", "prev406")
        for k in ("prev406", "final"):
            v = report[label][k]
            print(label, k, v["valid"], v["useful"], v["fp"], v["mae"])
    (HERE / "Extension410.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    import sys

    if "export" in sys.argv:
        export()
    run()
