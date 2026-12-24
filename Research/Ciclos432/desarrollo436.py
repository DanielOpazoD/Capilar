"""Compara políticas solo en los cuatro bancos usados para desarrollar 432."""

import json
from contextlib import ExitStack

from datos432 import HERE, SELECT, Z6
from metricas436 import READERS, mark, summarize
from motor436 import policy


def rows():
    with ExitStack() as stack:
        files = [
            stack.enter_context((Z6 / (name + ".jsonl")).open())
            for name in ("dev", "gpu", "espacio433", "reloj435")
        ]
        for i, lines in enumerate(zip(*files, strict=True)):
            if i // 960 not in SELECT:
                continue
            r, g, s, h = map(json.loads, lines)
            t, m, start, seed, prior, _, _, _, _, loss, c, b, _ = r
            out, reason = policy(prior, m, b, g, s, h, c, loss)
            row = {
                "T": t or "",
                "seed": seed,
                "start": start,
                "valid": m["valid"],
                "decision": reason,
            }
            for k, v in out.items():
                for j in ("side", "at", "t"):
                    row[k + "_" + j] = str(v[j]) if v and v[j] is not None else ""
            row["stats"] = {k: mark(row, k) for k in READERS}
            yield row


if __name__ == "__main__":
    rr = list(rows())
    assert len(rr) == 3840
    report = {
        str(n): summarize(rr[j * 960 : (j + 1) * 960])
        for j, n in enumerate((400, 418, 424, 430))
    }
    report["all"] = summarize(rr)
    for n, d in report.items():
        for k in ("prev430", "sinArea", "sinReloj", "final"):
            a, b = d["target"][k], d["all"][k]
            print(
                n,
                k,
                a["valid"],
                a["joint"],
                round(a["mae"] or 0, 4),
                d["seven"][k]["joint"],
                b["useful"],
                b["long"],
                b["fp"],
                b["under"],
                b["over"],
            )
        print(d["changes"]["all"]["prev430"])
    (HERE / "Desarrollo436.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
