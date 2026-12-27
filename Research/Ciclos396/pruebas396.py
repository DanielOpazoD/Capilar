"""Pruebas CPU. Solo la última necesita los perfiles históricos de desarrollo."""

import json
import sys
import unittest
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
for folder in ("Ciclos390", "Ciclos384"):
    sys.path.append(str(HERE.parent / folder))

from datos396 import U, split
from inferir396 import NAMES, raw, summarize
from nube.entrenar396 import assign
from train396 import Model, objective, train

CAL = {"classes": 1, "timing": 1, "side": 1}
WIDTHS = (3, 38, 38, 1, 38, 4, 76)
VARIANTS = list(product((False, True), repeat=2))


def fixture():
    # Cruce previo a 8 s y su control detenido, otro control y cruce a 8 s.
    x = torch.randn(4, 38, 96)
    y = torch.zeros(4, 42)
    y[:, 0] = torch.tensor([7.999, 0.0, 0.0, 8.0])
    y[1, 1] = 1
    y[3, 2] = 1
    y[:, 3:41] = torch.rand(4, 38)
    y[:, -1] = torch.tensor([1, 0, -1, -1])
    return x, y


class Architecture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def setUp(self):
        torch.manual_seed(396)
        self.x, self.y = fixture()

    def test_tasks(self):
        ids = []
        for group, worker in product(range(2), repeat=2):
            run = assign(group, worker)
            self.assertEqual(len({i % 4 for i in run}), 1)
            self.assertEqual({i // 4 for i in run}, set(range(4)))
            ids.extend(run)
        self.assertEqual(sorted(ids), list(range(16)))

    def test_arms_and_density(self):
        for local, specialist in VARIANTS:
            with self.subTest(local=local, specialist=specialist), torch.no_grad():
                model = Model(local, specialist).eval()
                out = model(self.x)
                self.assertEqual(
                    tuple(tuple(t.shape) for t in out), tuple((4, n) for n in WIDTHS)
                )
                self.assertTrue(torch.isfinite(torch.cat(out, dim=1)).all())
                experts = out[6].view(4, 2, 38)
                gate = out[3]
                if specialist:
                    p = (2 * gate).sigmoid()
                    expected = torch.lerp(
                        experts[:, 0].softmax(1), experts[:, 1].softmax(1), p
                    )
                    torch.testing.assert_close(out[1].exp(), expected)
                else:
                    expected = torch.lerp(experts[:, 0], experts[:, 1], gate.sigmoid())
                    torch.testing.assert_close(out[1], expected)
                alone = model(self.x[:1])
                modified = self.x.clone()
                modified[:, :, 80:] = 4.0
                for base, one, perturbed in zip(
                    out, alone, model(modified), strict=True
                ):
                    torch.testing.assert_close(base[:1], one, atol=2e-5, rtol=1e-5)
                    self.assertEqual(torch.equal(base, perturbed), not local)

    def test_independent_parameters(self):
        for local, specialist in VARIANTS:
            model = Model(local, specialist).eval()
            side = list(model.boundary.parameters())
            clock = [
                v for k, v in model.named_parameters() if not k.startswith("boundary.")
            ]
            outputs = model(self.x)
            outputs[5].sum().backward()
            self.assertTrue(all(t.grad is None for t in clock))
            self.assertTrue(all(t.grad is not None for t in side))
            model.zero_grad(set_to_none=True)
            out = model(self.x)
            sum(x.sum() for i, x in enumerate(out) if i != 5).backward()
            self.assertTrue(all(t.grad is None for t in side))
            self.assertTrue(all(t.grad is not None for t in clock))
            with torch.no_grad():
                for v in clock:
                    v.zero_()
                changed = model(self.x)
                self.assertTrue(torch.equal(changed[5], outputs[5]))
                self.assertFalse(torch.equal(changed[1], outputs[1]))

    def test_state_targets(self):
        model = Model(True, True).eval()

        # El único gradiente negativo en cada fila de logits identifica la clase.
        def grad(module, args, output):
            self.side = output
            output.retain_grad()

        handle = model.boundary.register_forward_hook(grad)
        loss = objective(model, self.x, self.y)
        handle.remove()
        loss.backward()
        self.assertEqual(self.side.grad.argmin(1).tolist(), [2, 1, 0, 3])
        self.assertEqual((self.side.grad < 0).sum(1).tolist(), [1] * 4)
        self.assertEqual(model.bins[29:31].tolist(), [7.75, 8.0])

    def test_dedicated_loss(self):
        # La supervisión por familia solo debe alcanzar el experto correcto
        # y solo para cruces de los brazos especializados en entrenamiento.
        for specialist, paired in product((False, True), (0, 1)):
            model = Model(True, specialist).eval()

            def capture(module, args, out):
                self.independent = out[-1]
                self.independent.retain_grad()

            hook = model.register_forward_hook(capture)
            loss = objective(model, self.x, self.y, paired, True)
            hook.remove()
            loss.backward()
            grad = self.independent.grad
            if not (specialist and paired):
                self.assertIsNone(grad)
            else:
                observed = grad.view(4, 2, 38).abs().sum(2) > 0
                self.assertEqual(
                    observed.int().tolist(), [[1, 0], [0, 0], [0, 0], [0, 1]]
                )

    def test_aggregate(self):
        a = np.zeros((16, 1, 198))
        for j in range(4):
            a[4 * j : 4 * j + 4, 0, 118 + j] = 50
        # Los primeros 8 modelos no reciben supervisión del reloj dedicado.
        a[:8, 0, 160 + 30] = 50
        a[8:, 0, 160 + 29] = 50
        a[:, 0, 122 + 31] = 50
        row = summarize(a, CAL)[0]
        keys = ["P0", "Ps", "Pshort", "Plong"]
        for j, label in enumerate(NAMES[:4]):
            self.assertAlmostEqual(row[label][keys[j]], 1.0)
        ensemble = row["conjunto"]
        for key in keys:
            self.assertAlmostEqual(ensemble[key], 0.25)
        self.assertAlmostEqual(ensemble["twoLong"], 0.0)
        self.assertAlmostEqual(ensemble["twoClock"], 7.75)
        a[:8, 0, 160:] = 0
        a[:, 0, 122:160] = 0
        self.assertEqual(summarize(a, CAL)[0]["conjunto"], ensemble)
        a[8:, 0, 160 + 30] = 100
        self.assertAlmostEqual(summarize(a, CAL)[0]["conjunto"]["twoLong"], 1.0)

    def test_reject_invalid(self):
        x = self.x.numpy().copy()
        for bad in (x[:, :37], x[:, :, :80], x[0], np.full_like(x, np.nan)):
            with self.assertRaises(ValueError):
                raw(bad)
        for bad in (
            np.zeros((8, 2, 198)),
            np.zeros((16, 2, 197)),
            np.full((16, 2, 198), np.inf),
        ):
            with self.assertRaises(ValueError):
                summarize(bad, CAL)

    def test_split_rules(self):
        self.assertEqual(split(6943, 1), "entrena")
        self.assertEqual(split(6944, 1), "verifica")
        self.assertEqual(split(7783, 2), "calibra")
        for block in (30501000, 30502000):
            values = [split(7784 + i, block + i) for i in range(1, 13)]
            self.assertEqual(values.count("calibra"), 6)
            self.assertEqual(values.count("verifica"), 6)
            self.assertTrue(all(values[i] != values[i + 6] for i in range(6)))

    def test_training_cpu(self):
        data = {"entrena": (self.x, self.y), "verifica": (self.x + 10, self.y)}
        for i in (0, 4, 8, 12):
            state, card = train(i, data, "cpu", 2, 4, 100)
            self.assertEqual(card["local"], i in (4, 12))
            self.assertEqual(card["specialist"], i >= 8)
            self.assertTrue(np.isfinite(card["minimum"]))
            np.testing.assert_allclose(state["center"], self.x.mean((0, 1)).numpy())
            np.testing.assert_allclose(
                state["scale"], self.x.std((0, 1)).numpy().clip(0.005)
            )
            self.assertTrue(all(np.isfinite(v).all() for v in state.values()))


@unittest.skipUnless(
    (U / "nube/banco396.npz").exists(), "Perfiles históricos locales ausentes"
)
class Historical(unittest.TestCase):
    def test_historical_only(self):
        rows = json.loads((U / "previos.json").read_text())
        self.assertEqual(len(rows), 8744)
        manifest = json.loads((HERE / "nube/matrices.json").read_text())
        archive = U / "nube/banco396.npz"
        self.assertEqual(sha256(archive.read_bytes()).hexdigest(), manifest["input"])
        counts = Counter(r["sha"] for r in rows)
        idx = defaultdict(list)
        for i, r in enumerate(rows):
            if r["latent"] and r["m"]["valid"] and counts[r["sha"]] == 1:
                idx[split(i, int(r["seed"]))].append(i)
        self.assertEqual(set(idx), {"entrena", "verifica", "calibra"})
        np.testing.assert_array_equal(
            np.load(U / "calibra.npy", allow_pickle=False), idx["calibra"]
        )
        x = np.load(U / "features.npy", mmap_mode="r", allow_pickle=False)
        self.assertEqual(x.shape, (8744, 38, 96))
        seen = set()
        with np.load(archive, allow_pickle=False) as d:
            self.assertEqual(
                set(d.files),
                {"entrena_x", "entrena_label", "verifica_x", "verifica_label"},
            )
            for key, ids in idx.items():
                rr = [rows[i] for i in ids]
                seeds = {r["seed"] for r in rr}
                self.assertFalse(seeds & seen)
                seen.update(seeds)
                card = manifest["stats"][key]
                self.assertEqual((len(rr), len(seeds)), (card["used"], card["hands"]))
                if key == "calibra":
                    continue
                v, y = d[key + "_x"], d[key + "_label"]
                self.assertEqual(
                    sha256(v.tobytes()).hexdigest(), manifest["hashes"][key + "_x"]
                )
                self.assertEqual(
                    sha256(y.tobytes()).hexdigest(), manifest["hashes"][key + "_label"]
                )
                np.testing.assert_array_equal(v, x[ids])
                self.assertEqual(y.shape, (len(rr), 42))
                self.assertTrue(np.isfinite(v).all() and np.isfinite(y).all())
                expected = [
                    [r["T"] or 0, r["case"] == "detenida", r["family"] == "doble"]
                    for r in rr
                ]
                np.testing.assert_allclose(y[:, :3], expected, atol=1e-6)
                mates = y[:, -1].astype(int)
                anchors = np.where((y[:, 0] > 0) & (mates >= 0))[0]
                other = mates[anchors]
                self.assertEqual(len(anchors), card["paired"])
                self.assertTrue((y[other, 1] == 1).all())
                np.testing.assert_array_equal(mates[other], anchors)
                for i, j in zip(anchors, other, strict=True):
                    for k in ("seed", "light", "family"):
                        self.assertEqual(rr[i][k], rr[j][k])


if __name__ == "__main__":
    unittest.main()
