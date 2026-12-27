"""Pruebas del criterio antes de abrir el examen, sin MP4 ni parámetros."""

from unittest.mock import patch
import unittest
import verificar173 as v


def metrics():
    return dict(positive=64, valid=10, hit=8, large=1, mae=0.3)


def bank():
    def setof():
        return dict(
            prior154=metrics(),
            prior160=metrics(),
            prior166=metrics(),
            base=metrics(),
            event=dict(metrics(), valid=11, hit=9, mae=0.29),
        )

    return dict(middle=setof(), all=setof(), new=dict(origin=[], base=[]))


class Rules(unittest.TestCase):
    def setUp(self):
        self.data = {k: bank() for k in v.suffix}

    def decision(self):
        files = {"Medidas" + v.suffix[k] + ".json": val for k, val in self.data.items()}

        def aggregate(rows, k):
            return self.data["estres"]["all"][k]

        files.update({"Lecturas" + tag + ".json": [] for tag in v.suffix.values()})
        with (
            patch.object(v, "stats", side_effect=aggregate),
            patch.object(v, "read", side_effect=files.get),
        ):
            return v.dictamen()["passAll"]

    def test_global(self):
        for change in [dict(valid=10), dict(large=2), dict(mae=0.301), dict(hit=8)]:
            self.data["estres"]["all"]["event"].update(change)
            self.assertFalse(self.decision())
            self.data["estres"] = bank()

    def test_accept(self):
        self.assertTrue(self.decision())
        self.data["173"]["all"]["event"] = metrics()
        self.assertTrue(self.decision())

    def test_shared_false_is_different_from_new(self):
        rr = [dict(T=None, key="a", start=1), dict(T=None, key="b", start=1)]
        fp = dict(onset=1, at=10.9, t90=6)
        for i, r in enumerate(rr):
            r.update(
                slot=i,
                idx=i,
                base=fp if i == 0 else None,
                origin=None,
                prev=None,
                last=None,
                reference=None,
                prior148=None,
                rescue=None,
                prior154=None,
                prior160=None,
                prior166=None,
                event=fp if i == 1 else None,
            )
        result = v.measure(rr, "estres")
        self.assertEqual(result["new"]["base"], ["b"])
        self.assertEqual(result["new"]["origin"], ["b"])

    def test_unique_false(self):
        for key in v.suffix:
            for ref in ("base", "origin", "prev", "last", "reference"):
                self.data[key]["new"][ref] = ["a"]
                self.assertFalse(self.decision())
                self.data[key] = bank()

    def test_criteria(self):
        for key, group in (("173", "all"), ("173", "middle"), ("estres", "middle")):
            for changes in (dict(mae=0.31), dict(large=2), dict(hit=7), dict(valid=13)):
                self.data[key][group]["event"].update(changes)
                self.assertFalse(self.decision())
                self.data[key] = bank()
            if group == "middle":
                self.data[key][group]["event"] = metrics()
                self.assertFalse(self.decision())

    def test_boundary(self):
        rows = [
            dict(
                T=t,
                idx=i,
                slot=i,
                key=str(i),
                start=1,
                base=None,
                prev=None,
                last=None,
                reference=None,
                prior148=None,
                rescue=None,
                prior154=None,
                prior160=None,
                prior166=None,
                origin=None,
                event=dict(onset=1, at=10.9, t90=t + 0.5),
            )
            for i, t in enumerate([6.0, 8.0])
        ]
        h = v.measure(rows, "estres")["middle"]["event"]
        self.assertEqual((h["positive"], h["valid"], h["hit"]), (1, 1, 0))


if __name__ == "__main__":
    unittest.main()
