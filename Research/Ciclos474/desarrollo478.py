"""Solo desarrollo para elegir la política de emisión."""

import json
from datos476 import WORK, HERE
from metricas478 import stats
from politica478 import reader

if __name__ == "__main__":
    rows = json.loads((WORK / "dev.json").read_text())
    assert (
        len(rows) == 144
        and len({r["seed"] for r in rows}) == 16
        and {r["tag"] for r in rows} == {"desarrollo"}
    )
    for r in rows:
        r["478"], r["reason"] = reader(r)
    report = {m: stats(rows, m) for m in ["460", "466S", "472R", "478"]}
    for m, v in report.items():
        print(
            m,
            [
                v[k]
                for k in ["correctLong", "claims", "fp", "wrong", "point", "hit", "mae"]
            ],
        )
    (HERE / "Desarrollo478.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
