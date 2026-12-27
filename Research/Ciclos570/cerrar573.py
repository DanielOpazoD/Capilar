"""Compromiso previo al cruce de resultados y referencias."""

import json
from observacion570 import HERE, WORK
from inferir573 import digest

SETS = ["ensayo", "cambio", "swift"]
FILES = [
    "observacion570.py",
    "train572.py",
    "banco571.py",
    "entradas573.py",
    "criterio573.py",
    "inferir573.py",
    "directa573.py",
    "producir573.py",
    "nativo574.sh",
    "BancoNativo574.swift",
    "Plan.md",
    "../Ciclos564/serie564.py",
    "../Ciclos564/anillo568.py",
    "../../iPhone/App/DirectSignal564.swift",
    "../../iPhone/App/DirectCapture.swift",
    "../../iPhone/Tests/DirectCaptureTest.swift",
    "nube/Nube.json",
]


def seal():
    receipts = {}
    for name in SETS:
        card = json.loads((WORK / f"{name}_recibo.json").read_text())
        assert card["entrada"] == digest(WORK / f"{name}_x.npz")
        assert card["salida"] == digest(WORK / f"{name}_salidas.npz")
        assert card["programa"] == digest(HERE / "inferir573.py")
        card["referencias"] = digest(WORK / f"{name}_y.json")
        receipts[name] = card
    return dict(
        archivos={p: digest(HERE / p) for p in FILES},
        pesos=[digest(HERE / "nube/pesos" / f"color{i}.npz") for i in range(16)],
        series=receipts,
    )


if __name__ == "__main__":
    path = HERE / "Sello573.json"
    if path.exists():
        assert json.loads(path.read_text()) == seal()
        print("Coincide con el cierre original")
    else:
        path.write_text(json.dumps(seal(), indent=2) + "\n")
