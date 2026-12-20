"""Conservar el par de archivos idénticos, incluyendo las dos etiquetas."""

import json, hashlib, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(copy=False):
    m = json.loads((ROOT / "simulador/IntegridadGlobal.json").read_text())
    (pair,) = m["byteIdenticalPairs"]
    assert pair["seed"] == 5000007 and pair["slots"] == [0, 1]
    rows = json.loads((ROOT / "r113/LecturasReto.json").read_text())
    rr = sorted([r for r in rows if r["key"] in pair["keys"]], key=lambda r: r["slot"])
    assert len(rr) == 2 and rr[0]["T"] is not None and rr[1]["T"] is None
    assert all(r["seed"] == pair["seed"] and r["slot"] == i for i, r in enumerate(rr))
    paths = []
    for i, r in enumerate(rr):
        f = ROOT / f"r113/gemelo{i}.mp4"
        if copy:
            src = (
                ROOT.parents[1]
                / "build/ciclos108/estres/reto/clips"
                / (r["key"] + ".mp4")
            )
            shutil.copyfile(src, f)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == pair["sha"]
        paths.append(f)
    assert paths[0].read_bytes() == paths[1].read_bytes()
    for name in ["origin", "anchor", "event"]:
        assert rr[0][name] == rr[1][name], name
    print("Gemelos idénticos, etiquetas opuestas, decisiones iguales.")


if __name__ == "__main__":
    import sys

    check("--copiar" in sys.argv)
