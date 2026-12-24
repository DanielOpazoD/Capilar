"""Desarrollo con bancos históricos, nunca con las manos de 442."""

import json
from contextlib import ExitStack

from politica436 import decide as previous

from datos438 import HERE, SELECT, Z6, Z7
from metricas442 import READERS, mark, summarize
from motor442 import decide


def data():
    with ExitStack() as stack:
        files = [
            stack.enter_context((root / (name + ".jsonl")).open())
            for root, name in (
                (Z6, "dev"),
                (Z6, "gpu"),
                (Z6, "espacio433"),
                (Z6, "reloj435"),
                (Z7, "gpu"),
                (Z7, "observador441"),
            )
        ]
        for i, lines in enumerate(zip(*files, strict=True)):
            if i // 960 not in SELECT:
                continue
            r, g, s, h, models, obs = map(json.loads, lines)
            t, m, start, seed, prior, _, _, _, _, loss, c, b, _ = r
            old = prior["final"]
            primary = previous({"prev430": old}, m, b, g["conjunto"], s, h, c, loss)[0]
            yield (t, m, start, seed, prior, b, g, s, h, c, loss, models, obs, primary)


def rows():
    for t, m, start, seed, prior, b, g, s, h, c, loss, models, obs, primary in data():
        readers, why, _ = decide(
            prior["final"], primary, m, b, (g, s, h), c, loss, (models, obs)
        )
        values = {**prior, "prev430": prior["final"], **readers}
        row = {
            "T": t or "",
            "seed": seed,
            "start": start,
            "valid": m["valid"],
            "decision": why,
        }
        for k in READERS:
            v = values[k]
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
        for k in ("prev430", "prev436r", "sinObservador", "sinAjuste", "final"):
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
        print(d["changes"]["all"]["prev436r"])
    (HERE / "Desarrollo442.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
