"""Cohort-level comparison. Never choose a rule from these scores."""

import csv, json, sys
import numpy as np
from evaluar61 import score, stats
from evaluar75 import interval
from inferir78 import HERE, HOME, load, predict, device, sha
from puerta78 import proposals, design, accept
from referencia78 import TRAIN, CAL, EXAM, get, entrada, match


def stamp():
    paths = [
        "Plan.md",
        "Diseno.md",
        "banco78.py",
        "entrenar78.py",
        "red78.py",
        "inferir78.py",
        "entrada78.py",
        "inicio78.py",
        "puerta78.py",
        "referencia78.py",
        "lector78.py",
        "gemelos78.py",
        "escalera78.py",
        "examen78.py",
        "Politica.json",
        "Entrenamiento.json",
        "selector.npz",
        "../Frontera77/Sello.json",
    ]
    return {p: sha(HERE / p) for p in paths}


def verify():
    if json.loads((HERE / "Sello.json").read_text()) != stamp():
        raise ValueError("Se modificó una entrada fijada")


def save(name, v):
    (HERE / name).write_text(
        json.dumps(v, indent=1, allow_nan=False, ensure_ascii=False)
    )


def run(g):
    m = entrada(g)
    arr = match(g, m)
    if g == EXAM:
        p = predict(load(device()), m["x"])
        a = design(m["x"], p)
        np.savez(HOME / f"{g}-78.npz", p=p, a=a)
    else:
        with np.load(HOME / f"{g}-78.npz") as data:
            p, a = data["p"], data["a"]
    vals = proposals(a, p)
    policy = json.loads((HERE / "Politica.json").read_text())
    proposals_by_id = dict(zip(m["key"], vals, strict=True))
    data = get(g)
    assert len(arr) == len(proposals_by_id)
    table = []
    for r in data:
        old = r["prior"]
        v = proposals_by_id.get(r["key"])
        had = bool(r["z"])
        new = accept(old, r["q"], v, had, policy)
        if old:
            assert old is new
        if new:
            assert 0 < new["t90"] <= 10
        row = {
            k: r[k]
            for k in (
                "group",
                "name",
                "key",
                "seed",
                "T",
                "start",
                "case",
                "glove",
                "mode",
            )
        }
        row.update(
            stage="previo" if had else ("recuperado" if v is not None else "ausente"),
            confidence=None if v is None else v[1],
            at=new and new["at"],
            onset=new and new["onset"],
        )
        for name, e in [("76", r["new"]), ("77C", old), ("78", new)]:
            row[name] = score(r, e)
        table.append(row)
    return table


def report(d):
    a = {l: stats([(r, r[l]) for r in d]) for l in ("76", "77C", "78")}
    a.update(
        newFP=sum(r["78"]["fp"] and not r["77C"]["fp"] for r in d),
        added=sum(r["78"]["valid"] and not r["77C"]["valid"] for r in d),
        gain=sum(r["78"]["hit"] and not r["77C"]["hit"] for r in d),
    )
    return a


def detail(rows):
    out = report(rows)
    for key in ("stage", "name", "glove", "mode"):
        out[key] = {
            str(s): report([r for r in rows if r[key] == s])
            for s in sorted({r[key] for r in rows})
        }
    out["duration"] = {
        str(lo): report([r for r in rows if r["T"] and lo <= r["T"] < hi])
        for lo, hi in [(0, 3), (3, 6), (6, 8), (8, 10)]
    }
    out["interval"] = interval(
        [
            dict(
                group=r["group"],
                seed=r["seed"],
                T=r["T"],
                **{"74B": r["77C"], "75": r["78"]},
            )
            for r in rows
        ]
    )
    b, c = out["77C"], out["78"]
    out["passes"] = bool(
        out["added"]
        and out["gain"]
        and c["precision"] >= b["precision"]
        and c["mae"] <= b["mae"]
        and not out["newFP"]
    )
    return out


def write(rows):
    flat = []
    for row in rows:
        d = {}
        for k, v in row.items():
            if isinstance(v, dict):
                d.update({k + "_" + name: s for name, s in v.items()})
            else:
                d[k] = v
        flat.append(d)
    with (HERE / "Comparacion.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(flat)


if __name__ == "__main__":
    if sys.argv[1] == "sellar":
        assert not (HERE / "Sello.json").exists()
        dev = {g: report(run(g)) for g in TRAIN + CAL}
        assert all(not d["newFP"] for d in dev.values())
        save("Desarrollo.json", dev)
        save("Sello.json", stamp())
    elif sys.argv[1] == "prueba":
        verify()
        rows = run(EXAM)
        assert (
            len(rows) == 2240
            and len({r["seed"] for r in rows}) == 200
            and len({r["key"] for r in rows}) == 2240
        )
        assert sum(r["T"] is not None for r in rows) == 400
        save("Resultados.json", detail(rows))
        write(rows)
