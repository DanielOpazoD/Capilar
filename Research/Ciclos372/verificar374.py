"""Comprobar la trazabilidad de los cuatro trabajadores y las dos arquitecturas."""

import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def verify():
    tree = HERE / "nube"
    report = json.loads((tree / "Nube.json").read_text())
    data = json.loads((tree / "matrices.json").read_text())
    assert report["verified"] and report["networks"] == 8
    assert report["sources"] == dict(
        model=digest(HERE / "train372.py"),
        program=digest(tree / "entrenar372.py"),
        input=data["input"],
    )
    assert data["source"] == digest(HERE / "matrices372.py")
    for i in range(8):
        path = tree / "pesos" / f"color{i}.json"
        card = json.loads(path.read_text())
        assert card["index"] == i and card["multi"] == (i >= 4)
        assert card["sha256"] == digest(path.with_suffix(".npz"))
        assert all(card[k] == v for k, v in report["sources"].items())
        assert card["steps"] >= 100 and card["minimum"] == min(
            x[-1] for x in card["trace"]
        )
    return report


if __name__ == "__main__":
    print(verify()["steps"])
