"""Verificar sin cargar PyTorch el origen y contenido de los pesos."""

import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = HERE / "nube"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def verify():
    info = json.loads((DIR / "Nube.json").read_text())
    inputs = json.loads((DIR / "matrices.json").read_text())
    assert info["networks"] == 16 and info["verified"]
    assert digest(HERE / "datos384.py") == inputs["source"]
    assert info["sources"] == {
        "input": inputs["input"],
        "model": digest(HERE / "train384.py"),
        "program": digest(DIR / "entrenar384.py"),
    }
    total = 0
    for i in range(16):
        f = DIR / "pesos" / f"color{i}.json"
        d = json.loads(f.read_text())
        assert (
            d["index"] == i
            and d["specialist"] == bool((i // 4) % 2)
            and d["ranking"] == (i >= 8)
        )
        assert d["sha256"] == digest(f.with_suffix(".npz"))
        assert all(d[k] == v for k, v in info["sources"].items())
        assert d["minimum"] == min(row[2] for row in d["trace"])
        total += d["steps"]
    assert total == info["steps"]
    return total


if __name__ == "__main__":
    print(verify())
