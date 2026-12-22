"""Réplica posterior, congelada antes de aplicar los lectores a la serie 280."""

import csv
import hashlib
import json
import sys

from informe335 import BASIC, CLOCK, FRESH, MODELS, SIGNALS, bootstrap
from respaldo334 import PARAM, ROOT, apply, report, rows

TABLE = "TomasReplica.csv"
SEAL = ROOT / "SelloReplica.json"


def seal():
    return {
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in (
            "Sello334.json",
            "replica334.py",
            "replica334.sh",
            "respaldo334.py",
            "Respaldo334.json",
            "confirmar334.py",
            "Replica.md",
            "Tomas335.csv",
            "Resultado335.json",
            "informe335.py",
        )
    }


def export():
    import evaluar335 as ev
    from entradas335 import init
    from sello334 import verify

    verify()
    init()
    ev.BUILD = ev.BUILD / "replica"
    dataset = ev.current("codec")
    header = BASIC + SIGNALS + [k + "_" + t for k in MODELS for t in CLOCK]
    with (ROOT / TABLE).open("w", newline="") as f:
        w = csv.DictWriter(f, header, lineterminator="\n")
        w.writeheader()
        for row in dataset:
            r = {k: row.get(k) for k in BASIC}
            r["serie"] = "replica"
            r.update({k: row["obs"].get(k) for k in SIGNALS})
            for k in MODELS:
                r.update({k + "_" + t: (row[k] or {}).get(t) for t in CLOCK})
            w.writerow(r)
    verify()


def tests(z):
    a, b = z["244"], z["334R"]
    return {
        "coverage": b["valid"] > a["valid"],
        "hit": b["hit"] > a["hit"],
        "precision": b["precision"] >= a["precision"],
        "mae": b["mae"] <= a["mae"],
        "side": b["correctSide"] >= a["correctSide"],
        "joint": b["joint"] >= a["joint"],
        "under": b["under"] <= a["under"],
        "over": b["over"] <= a["over"],
        "interval": b["intervalCovered"] >= 0.90 * b["valid"],
        "noAlarm": b["fp"] == 0,
        "noNewLarge": z["addedLarge"] == 0,
    }


def main():
    cfg = json.loads(PARAM.read_text())
    last = list(rows("Tomas335.csv"))
    history = [r for r in last if r["serie"] not in FRESH]
    original = [r for r in last if r["serie"] in FRESH]
    new = list(rows(TABLE))
    hands = {r["seed"] for r in new}
    assert len(hands) == 96 and not hands.intersection(r["seed"] for r in last)
    assert (
        len(history) == 50400
        and len(original) == 1344
        and len(new) == len({r["key"] for r in new}) == 384
    )
    out = {}
    for k, group in (
        ("archivo", history),
        ("exploratorio", original),
        ("mp4", [r for r in new if r["format"] == "mp4"]),
        ("rgb", [r for r in new if r["format"] == "rgb"]),
    ):
        z = report(group, cfg)
        if k in ("mp4", "rgb"):
            assert len(group) == len({r["sourceKey"] for r in group}) == 192
            assert (
                z["244"]["positive"] == 96
                and sum(1 for r in group if (r["T"] or 0) >= 8) == 48
            )
            z["tests"] = tests(z)
            z["bootstrap"] = bootstrap([apply(r, cfg) for r in group])
        out[k] = z
        print(
            k,
            [
                (
                    name,
                    *[
                        z[name][a]
                        for a in ("valid", "hit", "joint", "under", "over", "fp", "mae")
                    ],
                )
                for name in ("244", "334", "334R")
            ],
        )
    out["replicated"] = all(
        all(out[k]["tests"].values()) for k in ("mp4", "rgb")
    ) and all(
        not out[k]["addedFP"] and not out[k]["addedLarge"]
        for k in ("archivo", "exploratorio")
    )
    (ROOT / "Confirmacion334.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--cerrar" in sys.argv:
        with SEAL.open("x") as f:
            f.write(json.dumps(seal(), indent=2) + "\n")
    assert json.loads(SEAL.read_text()) == seal()
    if "--cerrar" not in sys.argv:
        if "--exportar" in sys.argv:
            export()
        main()
