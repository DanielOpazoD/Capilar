"""Contratos geométricos sin etiquetas temporales ni vídeos de evaluación."""

import json
import unittest
from pathlib import Path
from hashlib import sha256

import cv2 as cv
import numpy as np
from huella481 import footprint
from trayectoria480 import observe, predict, stabilize, TIMES
from recentrar481 import direct

cv.setNumThreads(1)
Y, X = np.indices((256, 144))


def scene(sign=1, blanch=True, motion=False):
    # Dos pulpejos texturizados. El operador horizontal abandona uno de ellos.
    cx = 51 if sign == 1 else 92
    cy = 72
    noise = np.random.default_rng(480).integers(-10, 11, (256, 144, 1))
    skin = (np.minimum((X - 51) ** 2, (X - 92) ** 2) < 19**2) & (Y > 36) & (Y < 236)
    rest = (np.where(skin[..., None], [70, 100, 152], [38, 32, 27]) + noise).astype(
        "u1"
    )
    frames = []
    disk = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / 120)
    for t in TIMES:
        f = rest.copy()
        if t > 0 and blanch:
            f[..., 1] += (24 * disk).astype("u1")
            f[..., 0] += (17 * disk).astype("u1")
        x = cx + sign * max(t, 0) * 350
        mask = (np.minimum((X - x) * sign, 0) ** 2 + (Y - cy) ** 2) <= 18**2
        f[mask] = [180, 94, 35]
        if motion:
            f = cv.warpAffine(
                f,
                np.float32([[1, 0, 3], [0, 1, -4]]),
                (144, 256),
                borderMode=cv.BORDER_REPLICATE,
            )
        frames.append(f)
    return rest, np.stack(frames), np.array([cx, cy])


OLD = Path(__file__).resolve().parents[2] / "build/ciclos468"


class Tests480(unittest.TestCase):
    def test_temporal_pairing(self):
        # La comparación tardía conserva solo los cuadros comunes.
        from auditar480 import trajectory

        before = list(range(19))
        after = [2 * v for v in before]
        before[14] = None
        after[16] = None
        sample = dict(case="llega", crf=0, track=dict(prior=before, recentered=after))
        q = trajectory([sample, dict(sample, crf=28)], 14, 17)
        self.assertEqual(q["expected"], 3)
        self.assertEqual(q["available_prior"], 2)
        self.assertEqual(q["available_recentered"], 2)
        self.assertEqual(q["prior"]["n"], 1)
        self.assertEqual(q["prior"]["mean"], 15)
        self.assertEqual(q["recentered"]["mean"], 30)

    def test_anatomical_ownership(self):
        from auditar480 import point

        owner = np.zeros((256, 144), "i1")
        owner[:, 60:] = 1
        owner[:, 120:] = -1
        ref = dict(zone=np.ones_like(owner) / owner.size, atlas=np.array([[50, 80]]))
        p = dict(owner=owner, target=0)
        self.assertFalse(point([50, 80], ref, p)["other"])
        self.assertTrue(point([85, 80], ref, p)["other"])
        self.assertTrue(point([125, 80], ref, p)["outside"])
        self.assertEqual(point(None, ref, p), {})

    @unittest.skipUnless((OLD / "verdad/31028052.npz").is_file(), "banco 472 opcional")
    def test_neighbor_472(self):
        """Incidente ya conocido. Control nulo con blanqueo intenso en otro dedo."""
        meta = json.loads((OLD / "banco/meta/31028052.json").read_text())
        previous = json.loads((OLD / "superficie472examen.json").read_text())
        with np.load(OLD / "verdad/31028052.npz") as z:
            goal = z["atlas"][0]
        self.assertEqual(len(meta), 9)
        for row in meta:
            k = row["key"]
            center = previous[k]["center"]
            path = OLD / "banco/clips" / (k + ".mp4")
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), row["sha"])
            with np.load(OLD / "banco/fotos" / (k + ".npz")) as cache:
                start = float(np.float32(cache["start"]))
            p = predict(path, start, center)
            if row["case"] == "nula":
                self.assertGreater(np.linalg.norm(goal - center["anchor"]), 30)
                self.assertIsNone(p["anchor"])
                self.assertFalse(direct(p))
            else:
                self.assertTrue(direct(p))
                self.assertLess(np.linalg.norm(goal - p["anchor"]), 3)

    def test_invalid(self):
        for t in (None, 0.12, 55):
            p = predict("", t, {})
            self.assertIsNone(p["anchor"])
            self.assertIsNone(p["score"])
            self.assertFalse(direct(p))
            json.dumps(p, allow_nan=False)

    def test_flat(self):
        rest, frames, _ = scene()
        same = np.broadcast_to(rest, frames.shape)
        self.assertIsNone(footprint(rest, same, TIMES))
        self.assertIsNone(observe(rest, same, {})["anchor"])

    def test_direction(self):
        for sign in (-1, 1):
            rest, frames, c = scene(sign)
            q = footprint(rest, frames, TIMES)
            self.assertGreater(sign * q["direction"][0], 0.9)
            self.assertLess(np.linalg.norm(q["tip"] - c), 5)
            self.assertGreater(q["dt"], 0)
            self.assertGreater(q["area"], 500)

    def test_camera(self):
        rest, frames, c = scene(motion=True)
        _, aff, ok = stabilize(rest, frames)
        self.assertTrue(all(ok[-3:]))
        self.assertLess(np.max(np.abs(aff[-3:, :, :2] - np.eye(2))), 0.02)
        self.assertLess(np.max(np.abs(aff[-3:, :, 2] - [3, -4])), 0.5)

    def test_contact(self):
        for sign in (-1, 1):
            rest, frames, c = scene(sign, motion=True)
            p = observe(rest, frames, dict(anchor=(c + [2, 1]).tolist()))
            self.assertTrue(direct(p), p)
            self.assertLess(np.linalg.norm(p["anchor"] - c), 2)
            self.assertTrue(0 <= p["score"] <= 1)
            self.assertEqual(len(p["trajectory"]), len(TIMES))
            self.assertEqual(len(p["registered"]), len(TIMES))
            self.assertLessEqual(p["area"], p["occlusionArea"])
            self.assertGreater(p["blanch"], 3)
            json.dumps(p, allow_nan=False)

    def test_no_response(self):
        rest, frames, c = scene(blanch=False)
        p = observe(rest, frames, dict(anchor=c.tolist()))
        self.assertFalse(direct(p))
        self.assertIsNotNone(p["score"])
        self.assertAlmostEqual(p["blanch"], 0, delta=0.2)

    def test_neighbor(self):
        rest, frames, c = scene()
        p = observe(rest, frames, dict(anchor=[92, 72]))
        self.assertTrue(direct(p), p)
        self.assertLess(np.linalg.norm(p["anchor"] - c), 5)


if __name__ == "__main__":
    unittest.main()
