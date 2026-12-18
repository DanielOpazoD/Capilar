"""Lectura de un MP4 con la misma configuración de registro del lote."""

from unittest.mock import patch

import cv2 as cv
import inferir67
import inferir68
from local71 import Extractor

from lector72 import Lector72


class LectorLocal72(Lector72):
    def __init__(self):
        super().__init__(device="cpu")
        self.tracker = [Extractor(inferir67.load(i)).eval() for i in range(3)]
        self.optics = [Extractor(net).eval() for net in inferir68.load()]


if __name__ == "__main__":
    import pruebas72

    cv.setNumThreads(1)
    with patch.object(pruebas72, "Lector72", LectorLocal72):
        pruebas72.test()
