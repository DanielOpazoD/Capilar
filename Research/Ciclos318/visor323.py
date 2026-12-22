"""Dos tomas de una mano de selección y su copia en H.264. Usar solo en el visor local."""

import base64
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from reposo69 import decode, segment

from comprimir319 import BUILD, DEST, code

ROOT = Path(__file__).resolve().parent


def trial():
    seed = 27000089
    with np.load(BUILD / f"{seed}.npz", allow_pickle=False) as f:
        out = {
            "seed": seed,
            "T": float(f["t"][1]),
            "stop": 1.0 - float(f["ceiling"]),
            "crf": int(f["crf"]),
        }
    for name, folder in [("original", BUILD / "clips"), ("recomprimido", DEST)]:
        clips = []
        dec = []
        for j in (1, 2):
            path = folder / (code(seed, j) + ".mp4")
            b = path.read_bytes()
            t, x = decode(path)
            pos = segment(t, x)
            assert isinstance(pos, dict)
            clips.append(
                {
                    "video": base64.b64encode(b).decode(),
                    "sha": hashlib.sha256(b).hexdigest(),
                    "onset": float(pos["start"]),
                }
            )
            cap = cv.VideoCapture(str(path))
            frames = []
            while True:
                ok, rgb = cap.read()
                if not ok:
                    break
                frames.append(rgb)
            cap.release()
            dec.append(np.stack(frames))
        assert dec[0].shape == dec[1].shape
        maxdiff = np.max(np.abs(dec[0].astype("i2") - dec[1]), axis=(1, 2, 3))
        assert clips[0]["onset"] == clips[1]["onset"]
        print(name, clips[0]["onset"], len(maxdiff), maxdiff.max(), (maxdiff > 0).sum())
        out[name] = {
            "clips": clips,
            "maxdiff": maxdiff.tolist(),
            "n": int((maxdiff > 0).sum()),
        }
    assert out["recomprimido"]["n"] == 0 and out["original"]["n"] > 0
    (ROOT / "Visor323.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    trial()
