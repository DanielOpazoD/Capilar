"""Escenario histórico de rescate sobre el lector 394. Se usa el banco abierto."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def backup(x):
    if x.shape != (38, 8) or not np.isfinite(x).all():
        raise ValueError("Perfil inválido")
    return float(x[24:, 0].mean()), float(np.median(x[24:, 1]))


def read():
    from politica394 import decide

    from datos396 import U, Z

    rows = json.loads((U / "previos.json").read_text())
    x = np.load(U / "features.npy", mmap_mode="r")[:, :, 72:80].astype(float)
    assert len(rows) == len(x) == 8744
    old = json.loads((Z / "previas.json").read_text())
    with (Z / "dev.jsonl").open() as f:
        for i, (r, prior, nn) in enumerate(zip(rows[:7784], old, f, strict=True)):
            w = prior["old"]
            a = json.loads(nn)["conjunto"]
            m = r["m"]
            if m["quality"] >= 0.08:
                continue
            v, why = decide(w["anterior"], w["final"], m, r["p"], r["e"], r["f"], a)
            if why != "tejido sin respaldo":
                continue
            v2, why2 = decide(
                w["anterior"],
                w["final"],
                dict(m, quality=0.08),
                r["p"],
                r["e"],
                r["f"],
                a,
            )
            if why2 == "tejido sin respaldo":
                continue
            assert v is None
            yield r, x[i], v2, "antiguo"
    with (HERE.parent / "Ciclos390/Evaluacion394.csv").open() as f:
        for i, (r, c) in enumerate(
            zip(rows[7784:], csv.DictReader(f), strict=True), 7784
        ):
            assert r["sha"] == c["sha"] and r["key"] == c["key"]
            m = r["m"]
            if c["decision"] != "tejido sin respaldo" or m["quality"] >= 0.08:
                continue
            a = {k[9:]: float(v) for k, v in c.items() if k.startswith("conjunto_")}
            a["trajectory"] = {"cross": float(c["fit_cross"])}

            def prev(k, c=c):
                return (
                    {
                        "side": int(c[k + "_side"]),
                        "t": float(c[k + "_t"] or 0),
                        "at": float(c[k + "_at"]),
                    }
                    if c[k + "_side"]
                    else None
                )

            out, why = decide(
                prev("anterior"),
                prev("ultima"),
                dict(m, quality=0.08),
                r["p"],
                r["e"],
                r["f"],
                a,
            )
            if why != "tejido sin respaldo":
                yield r, x[i], out, "390"


def details():
    for r, x, v, batch in read():
        support, zones = backup(x)
        t = r["T"]
        state = (
            "control" if not t else "fast" if t < 6 else "target" if t < 8 else "long"
        )
        optical = support >= 0.45 and zones >= 7 / 13
        progress = optical and r["f"]["drop_min"] > 0.02
        if v:
            assert v["side"] == -1
        yield {
            "batch": batch,
            "id": r["key"],
            "hand": r["seed"],
            "state": state,
            "truth": t,
            "support": support,
            "zones": zones,
            "drop": r["f"]["drop_min"],
            "optical": optical,
            "progress": progress,
            "clock": v["t"] if v else None,
            "early": bool(v and t and v["at"] < r["start"] + t - 1e-7),
        }


def report(rows):
    result = {}
    for label in ("antiguo", "390", "todos"):
        group = [r for r in rows if r["batch"] == label or label == "todos"]
        result[label] = {}
        for rule in ("sin_filtro", "optical", "progress"):
            cohort = [r for r in group if rule == "sin_filtro" or r[rule]]
            answers = [r for r in cohort if r["clock"] is not None]
            states = ("control", "fast", "target", "long")
            result[label][rule] = {
                "quality_only": {
                    s: sum(r["state"] == s for r in cohort) for s in states
                },
                "additional": {
                    s: sum(r["state"] == s for r in answers) for s in states
                },
                "hands": len({r["hand"] for r in answers}),
                "fp": sum(r["state"] == "control" or r["early"] for r in answers),
                "hits": sum(
                    r["state"] in ("fast", "target")
                    and abs(r["clock"] - r["truth"]) < 0.5
                    and not r["early"]
                    for r in answers
                ),
            }
    return result


def main():
    rows = list(details())
    data = {
        "metrics": report(rows),
        "cases": rows,
        "source": sha256((HERE / "calidad397.py").read_bytes()).hexdigest(),
    }
    (HERE / "Calidad397.json").write_text(
        json.dumps(data, allow_nan=False, indent=2) + "\n"
    )
    print(data["metrics"]["todos"], data["metrics"]["390"])


if __name__ == "__main__":
    main()
