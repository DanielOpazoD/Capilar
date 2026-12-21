"""Extraer un fotograma por toma tras medio segundo y verificar igualdad exacta RGB."""

from pathlib import Path
import json, hashlib, base64
import numpy as np
import cv2 as cv

ROOT = Path(__file__).resolve().parent
T = ROOT.parents[1] / "build/ciclos210"


def produce():
    cv.setNumThreads(1)
    hands = json.loads((ROOT / "frontera/Escenas.json").read_text())
    frames = {}
    aliases = {}
    for i, h in enumerate(hands):
        index = h["k0"] + int(np.floor((h["T"] + 0.5) * 30))
        for mode in ["frontera", "fina", "fuerte"]:
            frames.setdefault(mode, [])
            current = []
            for slot, clip in enumerate(h["clips"]):
                path = T / mode / "reto/clips" / (clip["key"] + ".mp4")
                assert (
                    hashlib.sha256(path.read_bytes()).hexdigest()
                    == h["copies"][mode]["sha"][slot]
                )
                cap = cv.VideoCapture(
                    str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
                )
                assert cap.isOpened()
                for _ in range(index):
                    assert cap.grab()
                ok, frame = cap.read()
                cap.release()
                assert ok
                tag = hashlib.sha256(frame.tobytes()).hexdigest()
                if tag not in aliases:
                    ok, code = cv.imencode(
                        ".webp", frame, [cv.IMWRITE_WEBP_QUALITY, 101]
                    )
                    assert ok and np.array_equal(
                        cv.imdecode(code, cv.IMREAD_COLOR), frame
                    )
                    aliases[tag] = base64.b64encode(code).decode("ascii")
                current.append(dict(id=tag, at=index / 30 - h["k0"] / 30))
            frames[mode].extend(current)
        if (i + 1) % 16 == 0:
            print(i + 1, len(aliases), flush=True)
    (ROOT / "Cuadros.js").write_text(
        "const frames="
        + json.dumps(frames, separators=(",", ":"))
        + ",pixels="
        + json.dumps(aliases, separators=(",", ":"))
        + ";\n"
    )


if __name__ == "__main__":
    produce()
