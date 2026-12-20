"""Comprobaciones de escala, recorte y reproducción exacta de una transformación conocida."""

from tempfile import TemporaryDirectory
from pathlib import Path
import cv2 as cv
import numpy as np
from camara79 import HOME, ARMS, jobs, lut, transform, patches
from entrada78 import single
from lector78 import Lector78
from camara79 import zones


def check_lut():
    linear = (np.arange(256) / 255.0) ** 2.2
    hard, soft, flux = lut(linear, np.ones(3), 1.2, 0.0)
    assert np.all(soft <= hard)
    for a in hard, soft:
        assert np.all(np.diff(a[0].astype(int), axis=0) >= 0) and a[0, 0].sum() == 0
    assert np.all(hard[0][flux >= 1.0] == 255)
    assert np.array_equal(hard[0][flux <= 0.72], soft[0][flux <= 0.72])
    # Comprobar que se recorta antes del promedio y que RGB/BGR conserva la posición.
    im = np.zeros((80, 48, 3), "uint8")
    im[33:36, 17:20] = [90, 100, 140]
    im[34, 18, 2] = 250
    xy = np.repeat([[18, 34]], 13, axis=0)
    raw = patches(im, xy)
    assert np.array_equal(raw[0, 4], [250, 100, 90])
    assert np.array_equal(raw[0, 0], [140, 100, 90])
    clip = flux[raw, np.array([2, 1, 0])] >= 1
    assert np.all(clip[:, :, 0].sum(1) == 1) and not clip[:, :, 1:].any()
    before = patches(cv.LUT(im, hard), xy)[0, :, 0].mean()
    after = hard[0, round(raw[0, :, 0].mean()), 2]
    assert before < after


def check_repeat():
    path, m, _ = next(jobs())
    d = HOME / m["key"]
    reader = Lector78()
    row = reader.analizar(path)
    windows = zones(path, row.get("seg"), row.get("points"))
    assert len(windows) == 38
    with (
        TemporaryDirectory(dir=HOME) as folder,
        np.load(d / "datos.npz", allow_pickle=False) as original,
    ):
        dest = {k: Path(folder) / (k + ".mp4") for k in ARMS[1:]}
        new = transform(path, dest, windows)
        for k, v in new.items():
            np.testing.assert_array_equal(original[k], v)
        for k, film in dest.items():
            assert film.read_bytes() == (d / film.name).read_bytes()
            x = single(film, reader.analizar(film))
            np.testing.assert_allclose(x, original[k], atol=1.0e-6, rtol=1.0e-6)


if __name__ == "__main__":
    check_lut()
    check_repeat()
    print("Transformaciones, recorte y perfiles reproducibles.")
