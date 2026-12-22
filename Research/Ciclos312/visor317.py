"""Incorporar cuatro MP4 sintéticos al panel, con el tiempo de cada ventana."""

import base64
import csv
import hashlib
import json
from pathlib import Path

from reposo69 import decode, segment

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build"


def generate():
    with (ROOT / "Trayecto317.csv").open() as f:
        keys = {r["seed"]: r["key"] for r in csv.DictReader(f)}
    folders = {"26306031": "ciclos306/frontera", "26400073": "ciclos312/examen"}
    folders.update({s: "ciclos312/frontera" for s in ("26606060", "26606077")})
    assert set(keys) == set(folders)
    data = {}
    for seed, key in keys.items():
        # Solo ensayos de los bancos sintéticos. Conservar el archivo íntegro.
        folder = BUILD / folders[seed] / "reto"
        rows = json.loads((folder / (seed + ".json")).read_text())
        assert any(
            r["key"] == key and r["seed"] == int(seed) and r["arm90"] == "movimiento"
            for r in rows
        )
        path = folder / "clips" / (key + ".mp4")
        t, x = decode(path)
        seg = segment(t, x)
        assert not isinstance(seg, str) and seg["start"] + 9.75 < t[-1]
        b = path.read_bytes()
        assert any(
            r["key"] == key and r["sha"] == hashlib.sha256(b).hexdigest() for r in rows
        )
        print(seed, seg["before"], seg["start"], len(b))
        data[seed] = {
            "key": key,
            "rest": seg["before"] / 2,
            "start": seg["start"],
            "sha256": hashlib.sha256(b).hexdigest(),
            "video": base64.b64encode(b).decode("ascii"),
        }
    (ROOT / "Visor317.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    generate()
