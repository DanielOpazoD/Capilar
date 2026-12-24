from reloj460 import apply, fit, FILE
from datos458 import WORK, OLD
import json
import numpy as np


def data():
    rows = []
    arrays = []
    for bank in ["436R", "442", "444", "454"]:
        for tag in (["desarrollo"] if bank in ("444", "454") else []) + [
            "examen",
            "replica",
        ]:
            path = (OLD if bank == "454" else OLD.parent / "ciclos444") / (bank + tag)
            table = json.loads(
                (
                    path.parent
                    / (path.name + (".json" if bank == "454" else "_score.json"))
                ).read_text()
            )
            rows.extend([dict(r, bank=bank) for r in table])
            arrays.append(np.load(path.with_suffix(".npy")))
    assert len(rows) == 3024 and len({r["key"] for r in rows}) == 3024
    return rows, np.concatenate(arrays)


def main():
    rows, x = data()
    np.savez_compressed(FILE, **fit(x, rows))
    out = {}
    for bank in ["436R", "442", "444", "454"]:
        mask = np.array([r["bank"] == bank for r in rows])
        train = [r for i, r in enumerate(rows) if not mask[i]]
        test = [r for i, r in enumerate(rows) if mask[i]]
        assert not {r["seed"] for r in train} & {r["seed"] for r in test}
        preds = apply(x[mask], fit(x[~mask], train))
        out.update({r["key"]: v for r, v in zip(test, preds, strict=True)})
        print(bank, len(preds), flush=True)
    (WORK / "forma.json").write_text(json.dumps(out, allow_nan=False))


if __name__ == "__main__":
    main()
