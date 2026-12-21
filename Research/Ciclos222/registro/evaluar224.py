"""Auditoría de registro. Las coordenadas de verdad solo llegan al evaluador."""

from pathlib import Path
from hashlib import sha256
import subprocess, json, sys
import numpy as np
import cv2 as cv
from superficie224 import Tracker, METHODS
from escenas224 import CASES, N, draw, initial, sources, HERE


def fingerprint():
    items = ["superficie224.py", "escenas224.py", "evaluar224.py", "Protocolo.md"]
    return {name: sha256((HERE / name).read_bytes()).hexdigest() for name in items}


def transcode(frames):
    # Un grupo cerrado por condición, sin predicción entre condiciones ni desde el futuro.
    x = frames.reshape(-1, 96, 96, 3)
    base = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
    ]
    b = subprocess.run(
        base
        + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            "96x96",
            "-r",
            "30",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "30",
            "-preset",
            "veryfast",
            "-x264-params",
            f"keyint={N + 1}:min-keyint={N + 1}:scenecut=0:open-gop=0:bframes=0:rc-lookahead=0",
            "-f",
            "h264",
            "-",
        ],
        input=x.tobytes(),
        check=True,
        capture_output=True,
    ).stdout
    raw = subprocess.run(
        base
        + [
            "-f",
            "h264",
            "-i",
            "-",
            "-threads",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-",
        ],
        input=b,
        check=True,
        capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype="u1").reshape(frames.shape)


def sequence(img, p, metadata):
    x = []
    y = []
    for case in CASES:
        frame, expected = zip(
            *(draw(img, p, metadata["seed"], case, i) for i in range(1, N + 1))
        )
        x.append([initial(img, case, metadata["seed"]), *frame])
        y.append(expected)
    return np.asarray(x), np.asarray(y)


def score(input_images, initial_points, truth, source):
    # La estimación se hace sin metadatos de condición, cámara, semilla o pose.
    results = []
    for idx, series in enumerate(input_images):
        reader = Tracker(series[0], initial_points)
        for j, frame in enumerate(series[1:]):
            estimates, path, why = reader.read(frame)
            row = [source, CASES[idx], j + 1, path, why]
            if estimates:
                anchor_errors = np.stack(
                    [
                        np.linalg.norm(estimates[m] - truth[idx, j], axis=1)
                        for m in METHODS
                    ]
                )
                assert (
                    anchor_errors.shape == (4, 13) and np.isfinite(anchor_errors).all()
                )
                row.extend(np.round(anchor_errors.mean(1).astype(float), 6).tolist())
                row.extend(
                    [
                        round(float(anchor_errors[-1, 0]), 6),
                        round(float(anchor_errors[-1].max()), 6),
                    ]
                )
            results.append(row)
    return results


def evaluate(pilot):
    cv.setNumThreads(1)
    cv.setRNGSeed(224)
    stage = "piloto" if pilot else "independiente"
    target = HERE / ("Piloto.json" if pilot else "Prueba.json")
    init = fingerprint()
    if not pilot:
        assert not target.exists()
        assert init == json.loads((HERE / "Sello.json").read_text())
    hands = []
    for metadata, a, p in sources(pilot):
        x, y = sequence(a, p, metadata)
        metadata["inputSHA256"] = sha256(x.tobytes()).hexdigest()
        z = transcode(x)
        metadata["h264SHA256"] = sha256(z.tobytes()).hexdigest()
        metadata["rows"] = score(x, p, y, "base") + score(z, p, y, "h264")
        hands.append(metadata)
        if len(hands) % 4 == 0:
            print(stage, len(hands), flush=True)
    assert len(hands) == (12 if pilot else 64)
    for name in ["key", "seed", "sha", "inputSHA256"]:
        assert len({r[name] for r in hands}) == len(hands)
        if not pilot:
            previous = json.loads((HERE / "Piloto.json").read_text())["hands"]
            assert not {r[name] for r in hands} & {r[name] for r in previous}
    assert init == fingerprint()
    output = dict(
        fingerprint=init,
        codec=subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[
            0
        ],
        columns=[
            "source",
            "case",
            "step",
            "path",
            "primaryStatus",
            *METHODS,
            "center",
            "worst",
        ],
        hands=hands,
    )
    target.write_text(
        json.dumps(output, separators=(",", ":"), allow_nan=False, ensure_ascii=False)
        + "\n"
    )


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "piloto":
        evaluate(True)
    elif mode == "sello":
        digest = fingerprint()
        assert digest == json.loads((HERE / "Piloto.json").read_text())["fingerprint"]
        with (HERE / "Sello.json").open("x") as f:
            json.dump(digest, f, indent=2)
            f.write("\n")
    elif mode == "prueba":
        evaluate(False)
    else:
        raise ValueError("Seleccionar piloto, sello o prueba")
