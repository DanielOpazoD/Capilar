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
    assert digest(HERE / "datos420.py") == inputs["source"]
    for name, expected in inputs["modules"].items():
        dep = HERE / name
        if not dep.is_file() and not (HERE / "../Ciclos414").exists():
            dep = DIR / "fuentes" / dep.name
        assert digest(dep) == expected
    assert info["sources"] == {
        "input": inputs["input"],
        "model": digest(HERE / "train420.py"),
        "program": digest(DIR / "entrenar420.py"),
    }
    total = 0
    for i in range(16):
        f = DIR / "pesos" / f"color{i}.json"
        d = json.loads(f.read_text())
        assert d["index"] == i and d["local"] and d["arm"] == i // 4 and d["specialist"]
        assert d["sha256"] == digest(f.with_suffix(".npz"))
        assert all(d[k] == v for k, v in info["sources"].items())
        assert d["minimum"] == min(row[2] for row in d["trace"])
        total += d["steps"]
    assert total == info["steps"]
    return total


if __name__ == "__main__":
    print(verify())
