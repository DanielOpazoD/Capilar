"""Informe autónomo con imágenes únicamente del generador y evidencias agregadas."""

import json
import shutil

from capas66 import save, sha

from banco69 import HERE, OUT, ROOT
from banco_lectura69 import read
from confirmar69 import guard


def deliver():
    guard()
    outcome = read(HERE / "Resultados.json")["report"]
    b = read(HERE / "Confirmacion.json")
    cases = read(ROOT / "ejemplos.json")
    assert len(cases) == 3 and cases[0]["real"] is None and cases[1]["new"] and cases[2]["new"] is None
    res = dict(total=outcome["total"], pressure=outcome["nuevas"]["pressure"], b=b, demo=cases)
    if (HERE / "Completo.json").exists():
        res["complete"] = read(HERE / "Completo.json")
    source = (HERE / "laboratorio.html").read_text()
    data = json.dumps(res, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    dest = OUT / "Capilar-69.html"
    dest.write_text(source.replace("/*DATOS*/", data))
    for name in (
        "Ver-Reposo-69.command",
        "README.md",
        "Plan.md",
        "Confirmacion.md",
        "Retos.md",
        "Nube.json",
        "Resultados.json",
        "Confirmacion.json",
        "Completo.json",
        "Normalizacion.json",
        "Retos.json",
        "RetosB.json",
        "Pruebas.json",
        "PruebasB.json",
    ):
        if (HERE / name).exists():
            shutil.copy2(HERE / name, OUT / name)
    save(
        OUT / "Huellas.json",
        {p.name: sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != "Huellas.json"},
    )
    print(dest, dest.stat().st_size)


if __name__ == "__main__":
    deliver()
