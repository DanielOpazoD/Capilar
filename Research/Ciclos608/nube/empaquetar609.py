"""Construir solo el código de las simulaciones, sin ficheros del teléfono."""

import ast
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
S = HERE.parent


def pack(dest):
    paths = [
        S / "objetivo608.py",
        S / "muestras609.py",
        S.parent / "Ciclos590/desafio594.py",
        S.parent / "Ciclos590/fisica590.py",
        S.parent / "Ciclos596/dominio596.py",
        S.parent / "Ciclos602/transferencia602.py",
        S.parent / "Ciclos576/observacion576.py",
    ]
    with zipfile.ZipFile(dest / "sim609.zip", "w") as z:
        for f in paths:
            code = f.read_text()
            if f.name == "observacion576.py":
                code = code[: code.index("PLANE =")]
            ast.parse(code)
            assert "/Users/" not in code
            z.writestr(zipfile.ZipInfo(f.name), code)
    files = [S / "red609.py", HERE / "entrenar609.py", dest / "sim609.zip"]
    result = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (dest / "frozen.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    print(pack(Path(sys.argv[1])))
