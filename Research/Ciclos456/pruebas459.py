"""Contratos geométricos y paridad opcional de la extracción, sin usar reservas."""

import json
import sys
from unittest.mock import patch
import cv2 as cv
import numpy as np

import rastreo459 as r


def unit():
    center = np.array([68.0, 104.0], "f")
    rng = np.random.default_rng(459)
    rest = cv.GaussianBlur(rng.integers(20, 222, (256, 144), dtype="u1"), (9, 9), 2)
    blank = np.full_like(rest, 210)
    assert not r.register(blank, blank, center)["valid"].any()
    assert not r.register(rest, blank, center)["valid"].any()
    shift = np.array([5.0, -4.0], "f")
    frame = cv.warpAffine(rest, np.column_stack([np.eye(2), shift]), r.SIZE)
    before = r.register(rest, frame, center)
    assert before["valid"].all()
    assert np.max(r.norm(before["xy"] - center - r.INNER - shift)) < 0.1
    masked = frame.copy()
    cv.circle(masked, tuple((center + shift).astype(int)), 7, 242, -1)
    assert not r.register(rest, masked, center)["valid"][0]
    assert np.allclose(before["xy"], r.register(rest, frame, center)["xy"])
    trajectory = np.repeat((center + shift)[None, :], 39, axis=0)
    trajectory[0] = center

    def source():
        return dict(center=(trajectory + 0.5) / [3.0, 3.2] - 0.5, start=3.0)

    with patch.object(r, "decode", return_value=(rest, [frame] * 19)):
        good = r.predict(None, source())
        trajectory[1:, 1] += 11
        mismatch = r.predict(None, source())
        assert good["score"] > 0.7 and mismatch["score"] < 0.2
        assert good["motion"] == mismatch["motion"] and mismatch["drift"] > 10
        assert good["drift"] < 0.1 and good["support"] == 1.0
    with patch.object(r, "decode", return_value=(rest, [blank] * 19)):
        assert r.predict(None, source())["score"] is None
    with patch.object(r, "decode", return_value=None):
        assert r.predict(None, source())["reason"] == "muestreo incompleto"
    trajectory[0] = np.nan
    assert r.predict(None, source())["score"] is None
    assert r.predict(None, dict(reject="anterior"))["score"] is None
    print("459 geometría y abstención correctas")


def parity():
    import banco454
    from mapa459 import WORK, compute

    root = banco454.ROOT
    seed = 31016015
    assert seed in banco454.GROUPS["desarrollo"]
    key = json.loads((root / "meta" / f"{seed}.json").read_text())[0]["key"]
    video = root / "clips" / f"{key}.mp4"
    with (
        np.load(root / "fotos" / f"{key}.npz") as prior,
        np.load(WORK / "track" / f"{seed}.npz") as synth,
    ):
        rest, frames = r.decode(video, float(prior["start"]))
        assert np.array_equal(rest, synth["rest"]) and np.array_equal(
            frames, synth["frames"]
        )
    cached = compute(root, key)
    single = r.predict(video)
    assert cached["score"] is not None
    for k in ("drift", "score", "support", "motion"):
        assert abs(single[k] - cached[k]) < 1e-5, (k, single, cached)
    assert single["reason"] == cached["reason"]
    print("459 paridad de píxeles, captura y mapa correcta", seed)


if __name__ == "__main__":
    assert __debug__
    cv.setNumThreads(1)
    unit()
    if "--paridad" in sys.argv:
        parity()
