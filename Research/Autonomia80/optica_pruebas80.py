"""Verificaciones sin lector. Repetición byte por byte y resistencia a etiquetas permutadas."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import numpy as np
import optica80 as sim


def exercise():
    name, seed = sim.SEEDS[0]
    a, b = json.loads((sim.ROOT / name / (str(seed) + ".json")).read_text())[:2]
    r, h, _, _ = next(sim.series(name, seed))
    field, meta = sim.relief(r, h, seed)
    doc = json.loads((sim.DEST / (str(seed) + ".json")).read_text())
    assert np.isfinite(field).all() and doc["atlas"] == meta
    assert float(field.std()) > 0.001
    with (
        TemporaryDirectory(dir=sim.DEST) as folder,
        patch.object(sim, "DEST", Path(folder)),
    ):
        (Path(folder) / "clips").mkdir()
        # El mismo MP4 con etiquetas del control. Cambiar esas etiquetas no debe afectar los píxeles.
        alt = dict(a, T=b["T"], mode=b["mode"], glove=not a["glove"])
        rows, clip = sim.process(name, seed, alt, field)
        assert [row["sha"] for row in rows] == [row["sha"] for row in doc["rows"][:3]]
        assert np.array_equal(clip, doc["clipStressRGB"][0])
    for stress in (False, True):
        cam = sim.Mobile(seed, stress)
        assert (np.diff(cam.tone.astype(int)) >= 0).all()
        assert cam.tone[0] == 0 and cam.tone[-1] == 255
        original = np.full((40, 32, 3), 140, "uint8")
        im = original.copy()
        x = np.zeros((40, 32), "f")
        out = cam(im, 0, x)
        assert np.array_equal(im, original) and out.shape == im.shape
        assert out.dtype == np.uint8 and np.isfinite(cam.gain)
    print(
        "Repetición MP4 exacta, etiquetas sin efecto, curvas monótonas y entrada intacta."
    )


if __name__ == "__main__":
    exercise()
