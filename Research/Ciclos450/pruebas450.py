import unittest
from serie450 import analyze, stats


def fixture():
    frames = []
    for i in range(33):
        t = i * 33333
        sample = dict(status="paired", camera=[i * 729, 0, 0], movie=[i * 729, 0, 0])
        frames.append(
            dict(
                cameraUS=t,
                movieUS=t,
                gap=False,
                issues=[],
                zones=[sample.copy() for _ in range(13)],
            )
        )
    return dict(
        schema="capilar-signal-450",
        pixelsPerZone=729,
        pairs=len(frames),
        frames=frames,
        maximumOffsetUS=0,
        gaps=0,
        dropped=0,
        skipped=0,
        originUSByZone=[0] * 13,
    )


class TestSignal(unittest.TestCase):
    def test_same(self):
        d = analyze(fixture())
        self.assertEqual(d["pairedFraction"], 1)
        self.assertEqual(d["windows"]["1000000"]["gain"], 1)
        self.assertEqual(d["windows"]["250000"]["maeRG"], 0)
        self.assertEqual(analyze(fixture(), 100000)["frames"], 29)

    def test_corrupt(self):
        for change in [
            dict(cameraUS=0),
            dict(movieUS=50000),
            dict(gap=True),
            dict(issues=["focus"]),
            dict(zones=[]),
        ]:
            doc = fixture()
            doc["frames"][1].update(change)
            with self.assertRaises(ValueError):
                analyze(doc)
        for change in [
            dict(pairs=0),
            dict(originUSByZone=[1] * 13),
            dict(maximumOffsetUS=4),
        ]:
            with self.assertRaises(ValueError):
                analyze(dict(fixture(), **change))

    def test_no_bridge(self):
        d = fixture()
        d["frames"][15]["zones"][0] = {
            "status": "movieClipped",
            "camera": [729 * 15, 0, 0],
        }
        result = analyze(d)["zones"]
        self.assertEqual(result[0]["1000000"]["windows"], 0)
        self.assertGreater(result[1]["1000000"]["windows"], 0)
        d = fixture()
        del d["frames"][16]
        d.update(gaps=1, pairs=32)
        d["frames"][16]["gap"] = True
        self.assertEqual(analyze(d)["windows"]["1000000"]["windows"], 0)

    def test_sign(self):
        row = stats([(5, 0.5), (-5, 3), (0.1, 10), (1, 1)])
        self.assertEqual(
            (row["informative"], row["reversals"], row["erased"]), (3, 1, 1)
        )


if __name__ == "__main__":
    unittest.main()
