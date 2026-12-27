"""Pruebas portátiles del reloj 394b con perfiles históricos y entradas artificiales."""

import copy
import json
import unittest

import reloj394b as lab

np = lab.np


class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = lab.read()
        cls.rows, cls.x, cls.y = lab.source(cls.data)
        cls.reference = json.loads((lab.HERE / "Reloj394b.json").read_text())

    def test_hand_partitions(self):
        for r in range(20):
            samples = []
            calibration = []
            for _, train, cal, test, i, j in lab.partition(lab.SEED + r):
                self.assertEqual((len(train), len(cal), len(test)), (60, 20, 20))
                self.assertEqual(set(train) | set(cal) | set(test), set(range(100)))
                self.assertEqual(set(i), set(range(120)))
                self.assertEqual(set(j), set(range(40)))
                samples.extend(test)
                calibration.extend(cal)
            self.assertEqual(sorted(samples), list(range(100)))
            self.assertEqual(sorted(calibration), list(range(100)))
        self.assertEqual(sum(self.y[:, 0] >= 8), 50)
        self.assertTrue((self.y[:, 1] == 0).all())

    def test_order_and_identifiers(self):
        p = copy.deepcopy(self.data)
        p["cases"].reverse()
        for i, row in enumerate(p["cases"]):
            row["seed"] = -1 - i
            row["stop"] = 0.25
        _, x, y = lab.source(p)
        np.testing.assert_array_equal(y, self.y)
        for name in lab.ARMS:
            np.testing.assert_array_equal(x[name], self.x[name])

    def test_exam_labels(self):
        # El cambio de etiquetas afecta otras rotaciones, nunca a su propia evaluación.
        a = self.x["crf28"]
        baseline, folds = lab.run(a, self.y, lab.SEED)
        for k in range(5):
            mask = folds == k
            y = self.y.copy()
            y[mask] = y[mask, ::-1] * 1.2
            out, _ = lab.run(a, y, lab.SEED)
            np.testing.assert_allclose(out[mask], baseline[mask], atol=1e-12)

    def test_pair_swap(self):
        for name in lab.ARMS:
            x = self.x[name]
            baseline, folds = lab.run(x, self.y, lab.SEED)
            # El orden de las etiquetas dentro de la mano se invierte a la vez.
            out, _ = lab.run(x[:, ::-1], self.y[:, ::-1], lab.SEED)
            np.testing.assert_allclose(out[:, ::-1], baseline, atol=1e-10)
            twin = x.copy()
            twin[folds == 1, 1] = twin[folds == 1, 0]
            out, _ = lab.run(twin, self.y, lab.SEED)
            np.testing.assert_allclose(
                out[folds == 1, 0], out[folds == 1, 1], atol=1e-12
            )
            np.testing.assert_allclose(
                out[folds == 1, 0], baseline[folds == 1, 0], atol=1e-12
            )

    def test_individual_blind_call(self):
        train, cal, exam = next(lab.partition(lab.SEED))[1:4]
        for x in self.x.values():
            pred = lab.reader(
                x[train].reshape(-1, 38), self.y[train].ravel(), x[cal, 1]
            )
            vec = pred(x[exam].reshape(-1, 38))
            single = pred(x[exam[0], :1])
            np.testing.assert_allclose(single[0], vec[0], atol=1e-12)
            check = pred(x[cal, 1])
            self.assertAlmostEqual(check[:, 0].max(), vec[0, 2])

    def test_saved_predictions(self):
        z = self.reference
        self.assertEqual(z["input"], lab.INPUT)
        self.assertEqual(z["protocol"], lab.PLAN)
        self.assertEqual(len(z["sensitivity"]), 20)
        for a in lab.ARMS:
            o, folds = lab.run(self.x[a], self.y, lab.SEED)
            for i, record in enumerate(z["rows"]):
                self.assertEqual(record["seed"], self.rows[i]["seed"])
                self.assertEqual(record["fold"], folds[i])
                row = record[a]
                np.testing.assert_allclose(row["scores"], o[i, :, 0], atol=1e-10)
                np.testing.assert_allclose(row["seconds"], o[i, :, 1], atol=1e-10)
                self.assertAlmostEqual(row["limit"], o[i, 0, 2])
            q = lab.score(self.x[a], self.y, o, folds)
            self.assertAlmostEqual(q["auc"], z["score"][a]["auc"])
            for g in ("all", "under8", "from8"):
                for key, value in q[g].items():
                    self.assertAlmostEqual(value, z["score"][a][g][key])
            self.assertEqual(
                z["delta"].get(a, {}).get("alarm", {}).get("increased", 0),
                sum(
                    r[a]["scores"][1] > r[a]["limit"]
                    and r["crf28"]["scores"][1] <= r["crf28"]["limit"]
                    for r in z["rows"]
                ),
            )


class Rule(unittest.TestCase):
    def test_bad_profiles(self):
        for x in [np.full((10, 38), np.nan), np.zeros((1, 39)), np.ones(38)]:
            with self.assertRaises(ValueError):
                lab.features(x)

    def test_constant_input(self):
        x = np.zeros((16, 38))
        labels = np.tile([7.0, 0], 8)
        out = lab.reader(x, labels, x[:4])(x[:3])
        np.testing.assert_allclose(out[:, 1], 7.0)
        self.assertFalse((out[:, 0] > out[:, 2]).any())

    def test_roc(self):
        s = np.array([[0, -1], [2, 1], [20, 19], [22, 21]])
        # El orden es perfecto dentro del par. Entre manos solo acierta la mitad.
        folds = np.array([0, 0, 1, 1])
        self.assertEqual(lab.concordance(s, folds), 0.5)
        self.assertEqual(lab.concordance(s * 0, folds), 0.5)
        self.assertEqual(lab.concordance(np.tile([1, 0], (4, 1)), folds), 1)

    def test_cutoffs(self):
        o = np.zeros((5, 2, 4))
        o[:, 0, 0] = [1, 1, 1, 1, 0]
        o[:, 0, 1] = [7.5, 8.0, 9.2, 7.95, 7.0]
        o[:, 1, 0] = [1, 0, 0, 0, 1]
        y = np.column_stack([[7, 7.9, 8.0, 8.0, 7], np.zeros(5)])
        e = lab.events(np.zeros((5, 2, 38)), y, o)
        self.assertEqual(e["right"].tolist(), [False, False, False, False, True])
        self.assertEqual(e["useful"].tolist(), [False, False, True, False, False])
        self.assertEqual(e["alarm"].tolist(), [True, False, False, False, True])
        self.assertEqual(int(e["under"].sum()), 1)
        self.assertEqual(int(e["over"].sum()), 1)


if __name__ == "__main__":
    unittest.main()
