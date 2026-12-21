"""Preparación local de cinco parejas sintéticas conocidas, sin inferencia."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SOURCE = REPO / "build/ciclos162/iphone"
CACHE = REPO / "build/ciclos168/iphone"
REPORT = HERE / "Preparacion.json"
FIXTURES = {"ejemplo": 527, "Destello": 421, "Lento": 938, "completa": 504, "brusca": 504}
DIRECT = "Directo.mov"
MOV = "Decodificado.mov"
FILES = (DIRECT, MOV, "Original.mov")
sys.path.insert(0, str(REPO / "Research/Ciclos162/captura"))
from importar162 import run, require


def digest(file: Path) -> str:
    require(not file.is_symlink() and file.is_file(), f"No se encontró el archivo regular {file.name}")
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path: Path, content: str):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as tmp:
        tmp.write(content)
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def save(path, result):
    write(path, json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def paths(name: str):
    require(name in FIXTURES, "Toma no incluida en este ensayo")
    base, dst = SOURCE/name, CACHE/name
    require(not base.is_symlink() and not dst.is_symlink(), "Carpeta no admisible")
    return base/"Capilar-162.cap162", dst


def check(row, src: Path, dst: Path):
    require(row["sha256_cap162"] == digest(src), "Cambió el paquete de entrada")
    for key in FILES:
        require(row["sha256_mov"][key] == digest(dst/key), f"Cambió {key}")


def load():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    require(report.get("sintetico") is True and report.get("cuadros") == sum(FIXTURES.values()),
            "Resumen de entrada incompatible")
    require([r["toma"] for r in report["tomas"]] == list(FIXTURES), "Cambió la selección de tomas")
    for row in report["tomas"]:
        require(row["cuadros"] == FIXTURES[row["toma"]], "Recuento incompatible")
        check(row, *paths(row["toma"]))
    return report


def prepare():
    CACHE.mkdir(parents=True, exist_ok=True)
    os.umask(0o077)
    rows = []
    for name, count in FIXTURES.items():
        src, dst = paths(name)
        before = digest(src)
        if dst.exists():
            record = dst/"metadatos.json"
            require(record.is_file() and not record.is_symlink(), "Falta el registro de la caché")
            row = json.loads(record.read_text(encoding="utf-8"))
            check(row, src, dst)
        else:
            with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
                folder = Path(tmp)/name
                summary = run(src, folder)
                require(before == digest(src), "Cambió la entrada durante la preparación")
                require(summary["cuadros"] == count, "Recuento de cuadros inesperado")
                row = dict(toma=name, **summary, sha256_cap162=before,
                           sha256_mov={key:digest(folder/key) for key in FILES})
                save(folder/"metadatos.json", row)
                folder.rename(dst)
        require(row["toma"] == name and row["cuadros"] == count, "Identidad inesperada")
        print(name, row["cuadros"], "cuadros por rama", flush=True)
        rows.append(row)
    save(REPORT, dict(sintetico=True, formato="RGB8 144 × 256 sin pérdidas", lector_ejecutado=False,
                      tiempos="PTS relativos de cada rama comprobados con OpenCV",
                      cuadros=sum(r["cuadros"] for r in rows), tomas=rows))


if __name__ == "__main__":
    prepare()
    load()
    print("PASS · huellas verificadas")
