import json
import unittest

from lotes564 import HERE
from serie564 import analyze


def fixture(which=""):
    return json.loads((HERE / f"muestras/fixture564{which}.json").read_text())


class Directa(unittest.TestCase):
    def test_13(self):
        out = analyze(fixture(), 4_000_000)
        self.assertEqual(
            (out["zonasConReferencia"], out["huecos"], out["pares"]), (13, 1, 0)
        )
        self.assertLess(abs(out["camara"]["cruceOptico"] - 7), 0.2)
        self.assertIsNone(out["t90"])
        self.assertNotIn("camara", analyze(fixture()))

    def test_no_inventar(self):
        x = fixture()
        for f in x["frames"]:
            if f["cameraUS"] > 11000000:
                f["zones"] = [{"status": "lost"} for _ in f["zones"]]
        self.assertIsNone(analyze(x, 4000000)["camara"]["cruceOptico"])
        y = fixture()
        for f in y["frames"]:
            if f["cameraUS"] >= 4_000_000:
                for q in f["zones"]:
                    if q.get("camera"):
                        q["camera"][0] = min(q["camera"][0], -0.13)
        self.assertIsNone(analyze(y, 4000000)["camara"]["cruceOptico"])

    def test_hueco(self):
        x = fixture()
        for f in x["frames"]:
            if f["cameraUS"] == 11_100_000:
                f["zones"][6] = {"status": "lost"}
        self.assertIsNone(analyze(x, 4000000)["camara"]["cruceOptico"])

    def test_control_estatico(self):
        x = fixture("-control")
        r = analyze(x, 1000000)
        self.assertEqual(r["pares"], 975)
        for c in ["camara", "mov"]:
            self.assertIsNone(r[c]["cruceOptico"])

    def test_rechazos(self):
        for edit in [
            lambda a: a["frames"][1].update(cameraUS=0),
            lambda a: a["frames"][0]["zones"][0]["camera"].__setitem__(0, float("nan")),
            lambda a: a["frames"][100]["zones"][3].update(camera=[0, 0, 0]),
            lambda a: a["frames"][1]["zones"].pop(),
        ]:
            x = fixture()
            edit(x)
            with self.assertRaises(ValueError):
                analyze(x)

    def test_mov(self):
        a = fixture("-paired")
        self.assertEqual(analyze(a)["pares"], 975)
        a["frames"][1]["movieUS"] += 5000
        with self.assertRaises(ValueError):
            analyze(a)
