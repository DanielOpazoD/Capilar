"""Congelar lecturas históricas con las siete versiones y 400."""

import csv
import json

from datos402 import HERE, V

REFS = (
    "base",
    "principal",
    "revisada",
    "anterior",
    "previa",
    "v388",
    "ultima",
    "referencia",
)


def pack(out, prior, latest):
    compact = {k: v for k, v in latest.items() if k not in ("trace", "density", "d")}
    converted = {k: out[k] for k in REFS[:5]}
    converted.update(
        v388=out["ultima"], ultima=out["referencia"], referencia=out["final"]
    )
    return {"out": converted, "prior": prior, "latest": compact}


def main():
    import desarrollo400
    from motor400 import policy

    rows = json.loads((V / "previos.json").read_text())
    result = []
    for r, w, n, s in desarrollo400.open_rows():
        out, _, _ = policy(w["out"], r["m"], r["p"], r["e"], r["f"], w["prior"], n, s)
        result.append(pack(out, w["prior"], n["conjunto"]))
    with (HERE.parent / "Ciclos396/Evaluacion400.csv").open() as stream:
        for r, q in zip(rows[len(result) :], csv.DictReader(stream), strict=True):
            assert r["key"] == q["key"] and r["sha"] == q["sha"]
            out = {}
            for k in (
                "base",
                "principal",
                "revisada",
                "anterior",
                "previa",
                "ultima",
                "referencia",
                "final",
            ):
                out[k] = (
                    {
                        "side": int(q[k + "_side"]),
                        "t": float(q[k + "_t"]) if q[k + "_t"] else None,
                        "at": float(q[k + "_at"]),
                    }
                    if q[k + "_side"]
                    else None
                )
            latest = {
                k[9:]: float(v) for k, v in q.items() if k.startswith("conjunto_")
            }
            result.append(pack(out, {"event": float(q["referencia_event"])}, latest))
    assert len(result) == len(rows) == 9704
    (V / "previas.json").write_text(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
