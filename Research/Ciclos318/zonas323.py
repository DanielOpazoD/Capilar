"""Localizar las 13 zonas del perfil óptico para la reproducción, sin introducirlas en el análisis."""

import base64
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / (name + "323.json")).read_text())


def samples():
    cases = load("Visor")
    return {
        "alarma": load("Ejemplo"),
        "original": cases["original"],
        "recomprimido": cases["recomprimido"],
    }


def export():
    from atlas181 import M
    from diagnostico317 import physical
    from extraer314 import init
    from registro313 import windows
    from trayectoria306 import sample

    from comprimir319 import BUILD, DEST, code

    init()
    data = {}
    for name, case in samples().items():
        data[name] = []
        for i, clip in enumerate(case["clips"]):
            if name == "alarma":
                home = BUILD.parent / "confirmacion" / "reto"
                path = home / "clips" / (clip["key"] + ".mp4")
            else:
                folder = BUILD / "clips" if name == "original" else DEST
                path = folder / (code(27000089, 1 + i) + ".mp4")
            assert hashlib.sha256(path.read_bytes()).hexdigest() == clip["sha"]
            observed = sample(path)
            xy = observed["zones"][1:, :, :2]
            onset = float(observed["start"])
            entry = {
                "sha": clip["sha"],
                "onset": onset,
                "xy": xy.astype(float).round(3).tolist(),
            }
            if name == "alarma":
                r = json.loads((home / "26800059.json").read_text())[4 + i]
                assert clip["key"] == r["key"]
                frames, _, t = windows(path)
                assert abs(t - onset) < 1e-6
                ref, _ = physical(path, r, frames, t)
                q = M.T @ ref[1:, :127, :2]
                entry["target"] = q.astype(float).round(3).tolist()
                entry["medianPixels"] = float(np.median(np.linalg.norm(q - xy, axis=2)))
            data[name].append(entry)
    (ROOT / "Zonas323.json").write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    )


def check():
    data = load("Zonas")
    for name, case in samples().items():
        assert len(case["clips"]) == len(data[name]) == 2
        for z, clip in zip(data[name], case["clips"], strict=True):
            assert (
                hashlib.sha256(
                    base64.b64decode(clip["video"], validate=True)
                ).hexdigest()
                == clip["sha"]
                == z["sha"]
            )
            for key in ["xy", "target"] if name == "alarma" else ["xy"]:
                a = np.array(z[key])
                assert (
                    a.shape == (38, 13, 2) and (a >= 0).all() and (a < [144, 256]).all()
                )
            if name == "alarma":
                assert (
                    abs(
                        z["medianPixels"]
                        - np.median(
                            np.linalg.norm(
                                np.array(z["target"]) - np.array(z["xy"]), axis=2
                            )
                        )
                    )
                    < 0.002
                )
    print("Seis películas verificadas", [e["medianPixels"] for e in data["alarma"]])


if __name__ == "__main__":
    import sys

    if "--exportar" in sys.argv:
        export()
    check()
