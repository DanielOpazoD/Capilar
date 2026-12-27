"""Pruebas de aislamiento de tomas y supervisión 623–624 sin abrir la reserva."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from objetivo608 import family

from exposicion623 import camera, observe, pairs
from nube.empaquetar624 import pack
from red624 import Joint

CLOUD = Path(__file__).resolve().parent / "nube"


def repeat(fn, *args):
    # Fijar solo el procesador simulado. El contenido de las entradas puede cambiar.
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(1624)
        return fn(*args)


class Supervision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        before = torch.get_num_threads()
        torch.set_num_threads(2)
        cls.addClassCleanup(torch.set_num_threads, before)
        # 594 contiene dos escenas ópticamente idénticas con causas opuestas.
        rows, truth = family("594", 8991624)
        cls.obs = tuple(
            torch.tensor(np.stack([r[j] for r in rows]), dtype=torch.float32)
            for j in (3, 4, 5)
        )
        cls.ideal = torch.from_numpy(truth)

    def test_identidad_y_cierre(self):
        z, q, pos = self.obs
        x, y = repeat(pairs, z, q, pos, self.ideal)
        self.assertEqual(x.shape, (8, 2, 101, 99))
        self.assertEqual(y.shape, (8, 2, 101, 3))
        torch.testing.assert_close(y[:, 0, :, :2], y[:, 1, :, :2], rtol=0, atol=0)
        tissue = self.ideal[..., 0].mean(2)
        original = z[:, 20:, :13, 0].mean(2)
        for j, measured in enumerate((z, repeat(camera, z))):
            optical = measured[:, 20:, :13, 0].mean(2)
            torch.testing.assert_close(y[:, j, :, 0], tissue)
            torch.testing.assert_close(y[:, j, :, 1], original - tissue)
            torch.testing.assert_close(y[:, j, :, 2], optical - original)
            torch.testing.assert_close(x[:, j, :, 96], optical)
            torch.testing.assert_close(y[:, j].sum(2), optical, atol=1e-6, rtol=1e-6)
        self.assertGreater(y[:, 1, :, 2].abs().max().item(), 0)
        self.assertEqual(torch.count_nonzero(y[:, 0, :, 2]), 0)

    def test_objetivo_invisible(self):
        x, y = repeat(pairs, *self.obs, self.ideal)
        changed, new_y = repeat(pairs, *self.obs, self.ideal + 3)
        torch.testing.assert_close(x, changed, rtol=0, atol=0)
        self.assertFalse(torch.equal(y, new_y))
        # Llegada y copia idéntica. Ni la referencia ni el índice deben distinguirlas.
        torch.testing.assert_close(x[0], x[3], rtol=0, atol=0)
        self.assertFalse(torch.equal(y[0], y[3]))

    def test_camara_estrictamente_causal(self):
        # Un impulso modifica la corrección solo a partir del cuadro siguiente.
        for k in (20, 64, 119):
            pulse = torch.zeros((16, 121, 21, 3))
            pulse[2, k, 6, 0] = 1
            correction = repeat(camera, pulse) - pulse
            self.assertEqual(torch.count_nonzero(correction[:, : k + 1]), 0)
            self.assertLess(correction[2, k + 1, 6, 0].item(), 0)
            correction[2] = 0
            self.assertEqual(torch.count_nonzero(correction), 0)
        with self.assertRaises(ValueError):
            camera(self.obs[0][:7])

    @torch.inference_mode()
    def test_aislamiento_del_lector(self):
        model = repeat(Joint).eval()
        z, q, pos = self.obs
        order = [7, 5, 6, 4, 1, 3, 0, 2]
        # Alterar las demás escenas y mover la elegida a otro lugar en el lote.
        other = [v[order].clone() for v in self.obs]
        for v in other:
            v[:6] += 1.75
            v[-1] -= 2.25
        one = model(observe(z[:1], q[:1], pos[:1]))
        batch = model(observe(z, q, pos))
        altered = model(observe(*other))
        for solo, a, b in zip(one, batch, altered, strict=True):
            torch.testing.assert_close(solo[0], a[0], atol=2e-5, rtol=2e-5)
            torch.testing.assert_close(a[0], a[3], atol=2e-5, rtol=2e-5)
            torch.testing.assert_close(a[0], b[6], atol=2e-5, rtol=2e-5)

    def test_lote_con_entradas_incompletas(self):
        import inferir625

        # Pesos locales aleatorios para ejercitar el lector sin usar la reserva.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(625)
            nets = [Joint().eval() for _ in range(4)]
        z, q, pos = [v.numpy().copy() for v in self.obs]
        z[2, -1] = np.nan
        q[4] = np.nan
        with patch.object(inferir625, "network", side_effect=lambda i, dev: nets[i]):
            a, u = inferir625.predict(z[:1], q[:1], pos[:1], ablation=True)
            b, v = inferir625.predict(z, q, pos, ablation=True)
        self.assertTrue(a["ok"][0])
        np.testing.assert_array_equal(np.flatnonzero(~b["ok"]), [2, 4])
        for k in a:
            with self.subTest(predictor=k):
                np.testing.assert_allclose(a[k][0], b[k][0], atol=3e-5, rtol=3e-5)
                np.testing.assert_allclose(b[k][0], b[k][3], atol=3e-5, rtol=3e-5)
        np.testing.assert_allclose(u[0], v[0], atol=3e-5, rtol=3e-5)
        np.testing.assert_allclose(v[0], v[3], atol=3e-5, rtol=3e-5)

    def test_entrenamiento_cpu(self):
        from nube.entrenar624 import train

        models = []
        for i in (0, 1):
            with (
                torch.random.fork_rng(devices=[]),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                state, card = train(i, steps=4, families=2, batch=16, device="cpu")
            self.assertEqual(card["steps"], 4)
            self.assertEqual(card["supervised"], bool(i))
            self.assertTrue(np.isfinite(card["history"]).all())
            self.assertTrue(all(np.isfinite(a).all() for a in state.values()))
            model = repeat(Joint)
            model.load_state_dict({k: torch.from_numpy(a) for k, a in state.items()})
            models.append(model)
        # El mismo inicio y los mismos pares dan actualizaciones distintas con supervisión.
        self.assertFalse(
            torch.equal(models[0].source[-1].weight, models[1].source[-1].weight)
        )


class Procedencia(unittest.TestCase):
    def test_reserva_fuera_del_ajuste(self):
        import ajustar625
        from referencia625 import CHECK, FIT, TEST

        self.assertTrue(set(FIT).isdisjoint(CHECK + TEST))
        self.assertTrue(set(CHECK).isdisjoint(TEST))
        # Incluso ante un error de programación impedir abrir las etiquetas.
        with patch.object(
            Path, "read_bytes", side_effect=AssertionError("Acceso indebido")
        ):
            for bank in CHECK + TEST:
                with self.assertRaises(ValueError):
                    ajustar625.load(bank)
            for bank in TEST:
                with self.assertRaises(ValueError):
                    ajustar625.read(bank)

    def test_fuentes(self):
        with tempfile.TemporaryDirectory() as d:
            actual = pack(Path(d))
        self.assertEqual(actual, json.loads((CLOUD / "Manifest624.json").read_bytes()))

    def test_pesos(self):
        if not (CLOUD / "Nube.json").is_file():
            self.skipTest("Pendiente el registro de entrenamiento de 624")
        runs = json.loads((CLOUD / "Nube.json").read_bytes())
        frozen = json.loads((CLOUD / "Manifest624.json").read_bytes())
        expected = {
            "program": frozen["entrenar624.py"],
            "model": frozen["red624.py"],
            "input": frozen["sim624.zip"],
        }
        self.assertEqual(runs["cycle"], 624)
        self.assertEqual(runs["networks"], 4)
        self.assertEqual(runs["sources"], expected)
        self.assertTrue(runs["verified"])
        steps = presentations = 0
        for i in range(4):
            with self.subTest(index=i):
                file = CLOUD / f"pesos/color{i}.npz"
                info = json.loads(file.with_suffix(".json").read_bytes())
                self.assertEqual(info["index"], i)
                self.assertEqual((info["group"], info["worker"]), divmod(i, 2))
                self.assertEqual(info["supervised"], bool(i))
                # 0 y 1 son la ablación pareada. 2 y 3 reciben familias distintas.
                replica = max(i - 1, 0)
                self.assertEqual(info["first"], 8000000 + 7000 * replica)
                self.assertEqual(info["seed"], 91624 + replica)
                self.assertEqual(info["families"], 6144)
                self.assertEqual(info["batch"], 128)
                self.assertEqual(info["steps"], 10600)
                steps += info["steps"]
                presentations += info["steps"] * info["batch"]
                self.assertEqual({k: info[k] for k in expected}, expected)
                self.assertEqual(
                    info["sha256"], hashlib.sha256(file.read_bytes()).hexdigest()
                )
                with np.load(file, allow_pickle=False) as f:
                    model = repeat(Joint)
                    model.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
        self.assertEqual(runs["steps"], steps)
        self.assertEqual(runs["presentations"], presentations)


if __name__ == "__main__":
    unittest.main()
