"""Sensibilidad del error 215 a la compresión. Análisis posterior, fuera del examen."""

from pathlib import Path
import sys, json, hashlib

root = Path(__file__).resolve().parent
dest = root / "Codificacion.json"


def read(p):
    return json.loads(p.read_text())


def generate(experiment=215, output=dest):
    from lector274 import analyze
    from rutas270 import T

    home = T / f"repeticion{experiment}"
    cases = read(home / "recodificacion.json")
    for v in cases:
        path = home / f"{v['slot']}-{v['crf']}.mp4"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == v["sha"]
        v["reading"] = analyze(path)
        print(v["slot"], v["crf"], v["reading"]["via"], flush=True)
    output.write_text(
        json.dumps(cases, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )


def verify():
    cases = read(dest)
    ref = read(root / "Caso215.json")
    assert len(cases) == 20 and len({r["sha"] for r in cases}) == 20
    for r in ref:
        sample = [c for c in cases if c["key"] == r["key"]]
        assert [v["crf"] for v in sample] == [14, 18, 23, 27, 31]
        for v in sample:
            assert v["slot"] == r["slot"]
            if v["crf"] == 27:
                for m, t in r["time"].items():
                    z = v["reading"].get(m)
                    assert bool(t) == bool(z) and (not z or abs(z["t90"] - t) < 0.001)
        print(
            r["mode"],
            [
                (
                    v["crf"],
                    round(v["reading"]["274"]["t90"], 3)
                    if v["reading"].get("274")
                    else None,
                )
                for v in sample
            ],
        )


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate()
    verify()
