"""Controles negativos del cotejo de imágenes sin abrir el examen."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import escenas245 as scenes


class Entrada(unittest.TestCase):
    def compare(self, sequence):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            files = root / scenes.GROUPS[0]
            files.mkdir(parents=True)
            for i in (1, 2):
                rows = [{"key": str(j), "seed": i} for j in (0, 1)]
                (files / f"{i}.json").write_text(json.dumps(rows))
            with patch.object(
                scenes, "first", side_effect=[(v, "108x192") for v in sequence]
            ):
                return scenes.scan(root, {}, {}, (2, 4))

    def test_empate_dentro_de_una_mano(self):
        r = self.compare("aabb")
        self.assertEqual(r["distinctFirstFrames"], 2)

    def test_identidad_ajena(self):
        with self.assertRaises(AssertionError):
            self.compare("aaaa")

    def test_cambio_en_misma_mano(self):
        with self.assertRaises(AssertionError):
            self.compare("aabc")

    def test_reloj_desplazado(self):
        with patch.object(scenes.cv, "VideoCapture") as reader:
            cap = reader.return_value
            cap.read.return_value = (True, unittest.mock.Mock(shape=(192, 108, 3)))
            cap.get.side_effect = [0, 30, 392]
            with self.assertRaises(AssertionError):
                scenes.first("sinvideo", {"fps": 30, "start": 3.0})
            cap.release.assert_called_once()


if __name__ == "__main__":
    unittest.main()
