"""Exploración posterior al examen. Recodificar no cambia el denominador ni la decisión primaria."""

from metricas269 import read, ROOT
import json, hashlib, sys

DEST = ROOT / "Codificacion.json"


def generate():
    from lector268 import analyze
    from rutas264 import T

    trial = read(ROOT / "lecturas/Jestres.json")
    out = []
    for seed in (19300005, 19300033):
        for slot in (0, 1):
            r = next(a for a in trial if a["slot"] == slot and a["seed"] == seed)
            path = T / "recodificados" / f"{seed}-{slot}.mp4"
            z = analyze(path)
            out.append(
                dict(
                    seed=seed,
                    slot=slot,
                    key=r["key"],
                    reference=r["T"],
                    sha14=hashlib.sha256(path.read_bytes()).hexdigest(),
                    original=r,
                    crf14=z,
                )
            )
    DEST.write_text(
        json.dumps(out, ensure_ascii=False, allow_nan=False, indent=1) + "\n"
    )


def check():
    rows = read(DEST)
    a = read(ROOT / "lecturas/Jestres.json")
    assert len(rows) == 4 and len({r["sha14"] for r in rows}) == 4
    for row in rows:
        assert row["original"] == next(v for v in a if v["key"] == row["key"])
        print(
            row["seed"],
            row["slot"],
            row["original"]["via"],
            row["crf14"]["via"],
            row["crf14"].get("268"),
        )
    for i in (0, 2):
        p, n = rows[i : i + 2]
        assert p["reference"] and not n["reference"]
        assert p["original"]["scores"] == n["original"]["scores"]
        assert p["original"]["268"] == n["original"]["268"]


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate()
    check()
