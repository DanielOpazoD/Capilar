"""Paridad de paquetes entre Swift y Python en los 200 perfiles simulados."""

import base64
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from color391 import HERE, encode


def check():
    data = json.loads((HERE / "Perfiles391.json").read_text())
    series = [rgb for case in data["cases"] for rgb in case["rgb"]]
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "prueba391"
        subprocess.run(
            ["swiftc", "Perfil391.swift", "Ensayo391.swift", "-o", exe],
            check=True,
            cwd=HERE,
            timeout=180,
        )
        res = subprocess.run(
            [exe],
            input=json.dumps(series).encode(),
            capture_output=True,
            check=True,
            timeout=60,
        )
        swift = [base64.b64decode(s, validate=True) for s in res.stdout.splitlines()]
    expected = [encode(rgb, hz) for rgb in series for hz in (1, 2, 4)]
    if not (len(expected) == 600 and swift == expected):
        raise RuntimeError("Los paquetes difieren")
    print(len(swift), hashlib.sha256(b"".join(swift)).hexdigest())


if __name__ == "__main__":
    check()
