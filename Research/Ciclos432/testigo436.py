"""Análisis descriptivo de disponibilidad de las referencias fuera del pulpejo."""

import json

from metricas436 import HERE, read


def main():
    from referencia392 import extract

    from banco436 import GROUPS, profiles

    rows = read()
    report = {}
    for tag in GROUPS:
        z = profiles(tag)
        ref = extract(z)
        selected = [r for r in rows if r["tag"] == tag]
        assert len(ref) == len(selected)
        for r, a in zip(selected, ref, strict=True):
            report[r["key"]] = {
                "windows": int((a[:, 13] > 0).sum()),
                "last": int((a[-6:, 13] > 0).sum()),
                "conflict": float(a[-6:, 14].mean()),
            }
    summary = {}
    for kind, rr in [
        ("all", rows),
        ("slow", [r for r in rows if 6 <= float(r["T"] or 0) < 8]),
        ("fp", [r for r in rows if r["stats"]["final"].get("fp")]),
    ]:
        q = [report[r["key"]] for r in rr]
        summary[kind] = {
            "n": len(q),
            "never": sum(not x["windows"] for x in q),
            "absentTail": sum(not x["last"] for x in q),
            "fullTail": sum(x["last"] == 6 for x in q),
        }
    print(summary)
    (HERE / "Testigo436.json").write_text(
        json.dumps({"summary": summary, "byKey": report}, indent=1, allow_nan=False)
        + "\n"
    )


if __name__ == "__main__":
    main()
