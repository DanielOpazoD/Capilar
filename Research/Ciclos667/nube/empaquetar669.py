"""Construir solo el código de las simulaciones, sin ficheros del teléfono."""

import ast
import hashlib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = HERE.parent


def pack(dest):
    paths = [S / "factorial667.py", S.parent / "Ciclos576/observacion576.py"]
    with zipfile.ZipFile(dest / "sim669.zip", "w") as z:
        for f in paths:
            code = f.read_text()
            if f.name == "observacion576.py":
                code = code[: code.index("PLANE =")]
            ast.parse(code)
            assert "/Users/" not in code
            z.writestr(zipfile.ZipInfo(f.name), code)
    files = [S / "red669.py", HERE / "entrenar669.py", dest / "sim669.zip"]
    result = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (dest / "frozen.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    print(pack(Path(sys.argv[1])))
