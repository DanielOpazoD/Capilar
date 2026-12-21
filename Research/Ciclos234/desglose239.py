"""Auditoría secundaria. Descomponer el cambio en fecha y admisión sin modificar la decisión."""

from comparar239 import series, compare, compact, group, ROOT, read, report, matched
import json
from collections import Counter
import sys


def extract(rows, history):
    from rutas234 import T, BUILD

    labels = {}

    def add(r, folder):
        paths = [
            p
            for p in (folder / r["bank"]).glob("*/" + str(r["seed"]) + ".json")
            if p.parent.name != "audit"
        ]
        assert len(paths) == 1, paths
        item = next(a for a in read(paths[0]) if a["key"] == r["key"])
        labels[r["key"]] = {
            name: item.get(name)
            for name in (
                "condition",
                "law",
                "ceiling",
                "glove",
                "fingers",
                "case",
                "mode",
                "crf",
            )
        }

    for r in rows:
        add(r, T / "banco")
    for name, v in history.items():
        for r in v:
            if not any(compare(r, k)[1] for k in ["220", "232", "238"]):
                continue
            if name == "extra":
                add(r, BUILD / "ciclos228" / "extra")
            elif name.isnumeric() and name != "185":
                add(r, BUILD / f"ciclos{int(name) - 5}" / "banco")
            elif not name.isnumeric():
                m = read(
                    BUILD / f"ciclos{int(name[:3]) - 5}" / name[3:] / "Manifiesto.json"
                )
                record = next(a for a in m if a["key"] == r["key"])
                labels[r["key"]] = {
                    k: record.get(k)
                    for k in ("case", "mode", "law", "ceiling", "condition")
                }
    (ROOT / "Escenarios.json").write_text(
        json.dumps(labels, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    )


def analyse(rows, history, full, labels):
    details = {}
    for name in ("glove", "fingers", "law", "condition", "case"):

        def tag(r):
            return str(labels[r["key"]][name])

        details[name] = {
            k: compact([r for r in rows if tag(r) == k])
            for k in sorted(set(map(tag, rows)))
        }
    fixed = {}
    for k in ("f25", "f50", "f100"):
        fixed[k] = dict(exam=matched(rows, k), history=matched(full, k))
    fp = []
    for lab, rr in [("239", rows), *history.items()]:
        for r in rr:
            flags = {k: bool(compare(r, k)[1]) for k in ("220", "232", "238")}
            if any(flags.values()):
                fp.append(
                    dict(
                        id=r["key"],
                        series=lab,
                        reader=flags,
                        scenario=labels.get(r["key"]),
                    )
                )
    for r in rows:
        r["dateOnly"] = dict(r["232"], t90=r["estimate"]) if r["232"] else None
        r["selectionOnly"] = dict(r["238"], t90=r["candidate"]) if r["238"] else None
    delta = {k: report(rows, k) for k in ("232", "dateOnly", "selectionOnly", "238")}
    status = Counter()
    for r in rows:
        for k in ("220", "232"):
            if r[k] and r["238"] and r["T"] is not None:
                old = compare(r, k)[0] < 0.5
                new = compare(r, "238")[0] < 0.5
                status[
                    k
                    + (
                        "Improve"
                        if new and not old
                        else "Worse"
                        if old and not new
                        else "Same"
                    )
                ] += 1
    return dict(
        strata=details, errors=fp, threshold=dict(status), effect=delta, fixed=fixed
    )


if __name__ == "__main__":
    rows, h, full = series()
    if "--extraer" in sys.argv:
        extract(rows, h)
    result = analyse(rows, h, full, group("Escenarios"))
    p = ROOT / "Desglose.json"
    if not p.exists():
        p.write_text(
            json.dumps(result, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(p) == result
    print(result["threshold"], len(result["errors"]))
