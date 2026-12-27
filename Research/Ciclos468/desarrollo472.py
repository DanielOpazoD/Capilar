"""Solo desarrollo. Cada mano aporta nueve archivos."""

import json
from datos470 import HERE, WORK
from metricas460 import compare
from politica472 import reader


def main():
    rows = json.loads((WORK / "dev.json").read_text())
    assert len(rows) == 288 and len({r["seed"] for r in rows}) == 32
    for r in rows:
        r["472"], r["reason"] = reader(r)
    report = {}
    for name, group in [
        ("todo", rows),
        ("lentos", [r for r in rows if r["T"] and 6 <= r["T"] < 8]),
        ("nuevo", [r for r in rows if r["bank"] == "472"]),
    ]:
        report[name] = {
            k: compare(group, k, "466S") for k in ["460", "466", "466S", "472"]
        }
        for k, v in report[name].items():
            print(
                name,
                k,
                *(v[a] for a in ["point", "hit", "fp", "wrong", "mae", "commonMAE"]),
            )
    (HERE / "Desarrollo472.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
