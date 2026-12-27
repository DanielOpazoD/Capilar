"""Comparar entradas RGB y tres codificaciones del par 6900052 sin consultar lectores."""

import json
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

import generar144 as g
from gemelos144 import twin

HERE = Path(__file__).resolve().parent
OUT = g.ROOT.parent / "compresion" / "6900052"
VARIANTS = (
    ("crf27", "libx264", "yuv420p", 27),
    ("crf18", "libx264", "yuv420p", 18),
    ("rgb0", "libx264rgb", "rgb24", 0),
)


def compare(left, right, pre, start_frame, fps, roi):
    assert left.shape == right.shape
    gap = np.abs(left.astype(np.int16) - right)
    mask = np.any(gap != 0, axis=-1)
    changed = np.flatnonzero(mask.any((1, 2)))
    first = int(changed[0]) if changed.size else None
    return dict(
        framesDifferent=len(changed),
        firstFrame=first,
        firstSecondsAfterWithdrawal=(first - start_frame) / fps if first is not None else None,
        priorToContactFramesDifferent=int(mask[:pre].any((1, 2)).sum()),
        priorToWithdrawalFramesDifferent=int(mask[:start_frame].any((1, 2)).sum()),
        pixelsDifferentAcrossFrames=int(mask.sum()),
        maximumGap=int(gap.max()),
        tissueFramesDifferent=int(mask[:, roi].any(1).sum()),
    )


def encode(cmd, variant, key, array):
    label, codec, fmt, crf = variant
    args = cmd.copy()
    args[args.index("-c:v") + 1] = codec
    args[args.index("-pix_fmt") + 1] = fmt
    args[args.index("-crf") + 1] = str(crf)
    folder = OUT / label
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{key}.mp4"
    with TemporaryDirectory(dir=folder) as work:
        tmp = Path(work) / target.name
        subprocess.run([*args, str(tmp)], input=array.tobytes(), check=True)
        if target.exists():
            assert g.base.digest(tmp) == g.base.digest(target)
        else:
            tmp.replace(target)
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "1", "-i", str(target),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "pipe:1",
    ])
    decoded = np.frombuffer(raw, dtype=np.uint8).reshape(array.shape)
    return decoded, g.base.digest(target)


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    g.init()
    seed = 6900052
    pair, = [r for r in g.base.read(g.ROOT / "intervencion.json")["byteIdenticalPairs"]
             if r["seed"] == seed and r["slots"] == [0, 1]]
    rows = g.base.read(g.FOLDER / f"{seed}.json")[:2]
    inputs = [g.FOLDER / "clips" / (r["key"] + ".mp4") for r in rows]
    assert all(g.base.digest(path) == pair["sha"] for path in inputs)
    capture = []
    info = twin(pair, capture)
    (cmd, left), (other, right) = capture
    assert cmd == other and cmd[cmd.index("-crf")+1] == "27"
    w, h = map(int, cmd[cmd.index("-s")+1].split("x"))
    shape = (info["frames"], h, w, 3)
    source = [np.stack(a).reshape(shape) for a in (left, right)]
    r, hand, _, _ = next(g.base.series("reto", seed))
    assert r["arm90"] == 0
    coords = g.base.sim.material(hand, r)[0]
    yy, xx = np.divmod(hand.layers[hand.target][0], w)
    roi = np.zeros((h, w), bool)
    for x, y in coords:
        use = (xx - x)**2 + (yy - y)**2 <= (1.5 * w / 90)**2
        roi[yy[use], xx[use]] = True
    assert roi.any()
    fps = rows[0]["fps"]
    pre_s = rows[0]["pre"]
    assert fps == 30 and pre_s == rows[1]["pre"] and pre_s > 0
    assert np.isclose(pre_s, rows[0]["start"] - rows[0]["pressure"] - 0.46)
    pre = int(np.sum(np.arange(shape[0]) / fps < pre_s))
    args = (pre, info["onsetFrame"], fps, roi)
    original = compare(*source, *args)
    assert original["framesDifferent"] == info["rawDifferentFrames"]
    assert original["firstFrame"] == info["rawFirstDifference"]
    assert original["priorToContactFramesDifferent"] == 0
    variants = {}
    for variant in VARIANTS:
        label, codec, fmt, crf = variant
        results = [encode(cmd, variant, key, a) for key, a in zip(info["keys"], source, strict=True)]
        images, hashes = zip(*results, strict=True)
        if label == "crf27":
            assert list(hashes) == [pair["sha"]] * 2
        if label == "rgb0":
            for x, y in zip(images, source, strict=True):
                np.testing.assert_array_equal(x, y)
        report = compare(*images, *args)
        # MAE entre cada versión y su propio RGB de entrada antes del contacto.
        delta = [x[:pre].astype(np.int16) - y[:pre] for x, y in zip(images, source, strict=True)]
        all_gap = np.abs(np.stack(delta))
        patch_gap = all_gap[:, :, roi, :]
        variants[label] = dict(
            **report, encoder=codec, pixelFormat=fmt, crf=crf, hashes=hashes,
            preSourceMAE=float(all_gap.mean()),
            tissuePreSourceMAE=float(patch_gap.mean()),
            tissuePreSourceBiasRGB=np.stack(delta)[:, :, roi, :].mean((0, 1, 2)).tolist(),
        )
    assert all(g.base.digest(path) == pair["sha"] for path in inputs)
    payload = dict(
        **pair, shape=shape, withdrawalFrame=info["onsetFrame"], fps=fps, keys=info["keys"],
        preSeconds=pre_s, preFrames=pre, tissuePixels=int(roi.sum()),
        inputHashes=[sha256(v.tobytes()).hexdigest() for v in source],
        inputComparison=original, variants=variants,
    )
    (HERE / "Compresion.json").write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
    print("OK", [original["framesDifferent"], *[v["framesDifferent"] for v in variants.values()]])


if __name__ == "__main__":
    main()
