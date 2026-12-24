"""Revisión emparejada al comprimir menos. Mismas manos, curvas y decisiones fijadas."""

import json
from metricas448 import HERE, bootstrap, summary, mark


def run():
    results = json.loads((HERE / "Contraste448.json").read_text())
    variants = {r["key"]: r["alternative"] for r in results["pairs"]}
    rows = []
    alerts = []
    for line in (HERE / "Evaluacion448.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row["key"] not in variants:
            continue
        row["442"] = row["448"]
        row["448"] = variants[row["key"]]
        before, after = [mark(row, row[k]) for k in ("442", "448")]
        if before["fp"] or after["fp"] or after["wrong"]:
            alerts.append(
                {k: row[k] for k in ("key", "seed", "neighbor", "T", "limit")}
                | {"crf28": row["442"], "crf18": row["448"]}
            )
        rows.append(row)
    output = {"alerts": alerts}
    for name, rs in [
        ("all", rows),
        ("slow", [r for r in rows if 6 <= (r["T"] or 0) < 8]),
    ]:
        assert summary(rs, "442") == results[name]["crf28"]
        assert summary(rs, "448") == results[name]["crf18"]
        output[name] = {
            "hands": len({r["seed"] for r in rs}),
            "intervals": bootstrap(rs),
        }
    (HERE / "Intervalos448.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )
    print(output["all"], output["slow"])


if __name__ == "__main__":
    run()
