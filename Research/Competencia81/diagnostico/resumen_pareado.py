"""Recalcular sin dependencias la comparación de 80 pares."""
import json
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/r81/pareado"
DATA = HERE / "Lecturas.json"


def export():
    fields = ["key", "seed", "sha", "mode", "T", "start", "arm", "base", "event"]
    data = []
    for i in range(1, 41):
        batch = json.loads((HOME / f"read{i}.json").read_text())
        data.append([{k: r[k] for k in fields} for r in batch])
    DATA.write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")


def measures(row, label):
    e = row[label]
    if e is None:
        return False, False, None
    assert 0 < e["t90"] <= 10
    if row["T"] is None or e["at"] + 1e-7 < row["start"] + row["T"]:
        return False, True, None
    err = abs(e["t90"] - row["T"])
    return err < .5, False, err


def summary(pairs, label):
    def single(rows):
        m = [measures(r, label) for r in rows]
        errors = [e for h, f, e in m if e is not None]
        return dict(n=len(m), hit=sum(h for h, f, e in m), fp=sum(f for h, f, e in m),
                    valid=len(errors), mae=mean(errors) if errors else None)
    flags = [(measures(a, label)[0], measures(b, label)[0]) for a, b in pairs]
    return dict(without=single([a for a, b in pairs]), rebound=single([b for a, b in pairs]),
                both=flags.count((True, True)), onlyWithout=flags.count((True, False)),
                onlyRebound=flags.count((False, True)), neither=flags.count((False, False)))


def evaluate():
    data = json.loads(DATA.read_text())
    assert len(data) == 40
    assert len({r["key"] for batch in data for r in batch}) == 320
    assert len({r["sha"] for batch in data for r in batch}) == 320
    pairs, controls = [], []
    for i, rows in enumerate(data):
        seed = (3670001 if i < 20 else 3671001) + i % 20
        assert len(rows) == 8 and all(r["seed"] == seed for r in rows)
        for j, k in [(0, 6), (2, 7)]:
            a, b = rows[j], rows[k]
            assert a["mode"] == "completa" and b["mode"] == "rebote"
            assert a["T"] == b["T"] and (a["T"] >= 6) == (j == 2)
            pairs.append((a, b))
        controls.extend(rows[j] for j in (1, 3, 4, 5))
    assert len(controls) == 160 and all(r["T"] is None for r in controls)
    out = {}
    for name, label in [("80C", "base"), ("81", "event")]:
        groups = dict(all=pairs, slow=[p for p in pairs if p[0]["T"] >= 6],
                      testigo=[p for p in pairs if p[0]["arm"] == "testigo"],
                      prueba=[p for p in pairs if p[0]["arm"] == "prueba"])
        result = {k: summary(v, label) for k, v in groups.items()}
        result["falseControls"] = sum(measures(r, label)[1] for r in controls)
        out[name] = result
    return out


if __name__ == "__main__":
    if "--export" in sys.argv:
        export()
    path = HERE / "Pareado.json"
    result = evaluate()
    if "--export" in sys.argv:
        path.write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads(path.read_text())
    for k, v in result.items():
        print(k, v["all"], v["slow"], v["falseControls"])
