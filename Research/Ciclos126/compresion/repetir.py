"""Pérdida de la señal diferencial de 5 parejas de estrés. Sin lectores aprendidos."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

from gemelos126 import twin
import generar126 as g

HERE = Path(__file__).resolve().parent
OUT = g.ROOT.parent / 'compresion'


def zones(seed):
    r, h, _, _ = next(g.base.series("reto", seed))
    assert not r["arm90"] and r["move"] == 0
    height, w = h.rest.shape[:2]
    positions = g.base.sim.material(h, r)[0]
    assert positions.shape == (13, 2)
    yy, xx = np.divmod(h.layers[h.target][0], w)
    groups = []
    for x, y in positions:
        keep = (xx - x)**2 + (yy - y)**2 <= (1.5 * w / 90)**2
        assert keep.any()
        groups.append((yy[keep], xx[keep]))
    return groups, height, w


def stats(pair, regions, t, ref=None):
    diff = pair[0].astype("i2") - pair[1]
    pixels = np.any(diff != 0, axis=-1).sum((1, 2))
    signal = np.stack([diff[:, y, x, :].mean(axis=1) for y, x in regions], axis=1)
    if ref is None:
        ref = signal
    def first(x):
        ix = np.flatnonzero(x)
        return float(t[ix[0]]) if len(ix) else None

    def rms(x):
        return float(np.sqrt(np.mean(np.square(x))))

    out = dict(firstPixel=first(pixels), firstZone=first(np.any(signal != 0, axis=(1, 2))))
    for name, a, b in (("early", 0, 0.5), ("late", 0.5, 2)):
        use = (t >= a) & (t < b)
        assert int(use.sum()) == round(30 * (b - a))
        out[name] = dict(
            changedPixels=int(pixels[use].sum()),
            changedFrames=int(np.count_nonzero(pixels[use])),
            rms=rms(signal[use]),
            errorRMS=rms(signal[use] - ref[use]),
            redGreenErrorRMS=rms(np.diff(signal[use, :, :2] - ref[use, :, :2], axis=-1)),
        )
    return out, signal


def decoded(path):
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-6
        frames = []
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            frames.append(bgr[:, :, ::-1])
        return np.stack(frames)
    finally:
        cap.release()


def run(case):
    seed = case["seed"]
    assert case["arm"] == "limpio" and case["decodedFirstMinusT90"] > 0.5
    rows = g.base.read(g.FOLDER / f"{seed}.json")[:2]
    hashes = [p["sha"] for p in rows]
    capture = []
    replay = twin(dict(seed=seed, slots=[0, 1], shaPair=hashes), capture)
    (cmd, a), (other, b) = capture
    assert cmd == other
    orig = int(cmd[cmd.index("-crf") + 1])
    assert orig == case["crf"] and orig > 18
    regions, h, w = zones(seed)
    assert cmd[cmd.index("-s") + 1] == f"{w}x{h}"
    shape = (replay["frames"], h, w, 3)
    source = [np.stack(x).reshape(shape) for x in (a, b)]
    t = np.arange(shape[0]) / 30 - rows[0]["start"] - rows[0]["T"]
    raw, reference = stats(source, regions, t)
    assert np.isclose(raw["firstPixel"], case["rawFirstMinusT90"])
    reports = {}
    with TemporaryDirectory(dir=g.ROOT.parent) as tmp:
        for label, crf in (("original", orig), ("crf18", 18), ("crf12", 12),
                           ("crf0", 0), ("rgb0", 0)):
            args = cmd.copy()
            args[args.index("-crf") + 1] = str(crf)
            if label == "rgb0":
                args[args.index("-c:v") + 1] = "libx264rgb"
                args[args.index("-pix_fmt") + 1] = "rgb24"
            frames = []
            size = 0
            for i, stream in enumerate(source):
                f = Path(tmp) / f"{label}-{i}.mp4"
                subprocess.run([*args, str(f)], input=stream.tobytes(), check=True)
                size += f.stat().st_size
                if label == "original":
                    assert g.base.digest(f) == hashes[i]
                dest = OUT / label / "clips" / (rows[i]["key"] + ".mp4")
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists():
                    assert g.base.digest(dest) == g.base.digest(f)
                else:
                    f.replace(dest)
                value = decoded(dest)
                assert value.shape == shape
                if label == "rgb0":
                    np.testing.assert_array_equal(value, stream)
                frames.append(value)
            row, _ = stats(frames, regions, t, reference)
            if label == "original":
                assert np.isclose(row["firstPixel"], case["decodedFirstMinusT90"])
            if label == "rgb0":
                assert row == raw
            reports[label] = dict(**row, bytes=size)
    return dict(seed=seed, crf=orig, raw=raw, encoded=reports)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    cases = g.base.read(HERE.parent / "reto/Repeticion.json")
    assert len({c["seed"] for c in cases}) == len(cases) == 5
    with ProcessPoolExecutor(2, initializer=g.init) as pool:
        data = list(pool.map(run, cases))
    g.base.atomic(HERE / "Comparacion.json", data)
    for label in data[0]["encoded"]:
        manifest = []
        for case in cases:
            source = g.base.read(g.FOLDER / (str(case["seed"]) + ".json"))[:2]
            for rec in source:
                path = OUT / label / "clips" / (rec["key"] + ".mp4")
                crf = rec["crf"] if label == "original" else int(label[3:])
                manifest.append(dict(rec, sha=g.base.digest(path), crf=crf))
        assert len(manifest) == len({r["sha"] for r in manifest}) == 10
        g.base.atomic(OUT / label / "reto.json", manifest)
    print("OK", len(data))
