"""Pruebas sin lectores ni archivos de examen."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import contraste631
from contraste631 import CAMERAS, NETWORKS, summarize


def replica(truth):
    cases = [
        "llega",
        "detenida",
        "sombra",
        "copia",
        "extendida",
        "giro",
        "mixta",
        "pendiente",
    ]
    rows = [
        {"caso": k, "verdad": truth if i == 0 else None} for i, k in enumerate(cases)
    ]
    cameras = {}
    for c, k in enumerate(CAMERAS):
        t = np.full(8, truth + 0.25 * c)
        score = np.array([truth, 0, 0, truth, 0, 0, -1, 9])
        cameras[k] = {m: (t, score) for m in NETWORKS}
    return rows, cameras


class Analysis(unittest.TestCase):
    def test_development_requests_only_development_caches(self):
        rows, _ = replica(2)
        for i, r in enumerate(rows):
            r["id"] = f"0.{i}"
        x = np.arange(8, dtype=float)
        f = {"t": x, "score": x}
        g = {
            "t": x + 1,
            "score": x,
            "cleanScore": x,
            "trainedScore": x,
            "control": x + 2,
            "trained": x + 3,
        }
        with (
            TemporaryDirectory() as d,
            patch.object(contraste631, "WORK", Path(d)),
            patch.dict(contraste631.SPLITS, {"d630": (0, 1)}),
            patch("inferir631.cached", return_value=({}, f, g)) as cached,
        ):
            for camera in CAMERAS:
                (Path(d) / f"d630{camera}.json").write_text(json.dumps(rows))
            contraste631.main(False)
            self.assertEqual(
                [a.args[0] for a in cached.call_args_list],
                ["d630" + k for k in CAMERAS],
            )
            result = json.loads((Path(d) / "contraste631_desarrollo.json").read_text())
            base = result["d630"]["base"]
            self.assertEqual(
                [base[k]["tramos"]["todas"]["sesgo"] for k in NETWORKS], [0, 1, -2, -1]
            )

    def test_exact_half_second_is_an_error_and_no_time_clipping(self):
        out = summarize(replica(2), replica(7.75))
        for name in NETWORKS:
            slow = out["deriva"][name]["tramos"]["limite"]
            self.assertEqual(slow["sesgo"], 0.5)
            self.assertEqual(slow["estricto"], 0)
            all_rows = out["tono"][name]["tramos"]["todas"]
            self.assertEqual(all_rows["estricto"], 2)
            self.assertEqual(all_rows["cambioMedio"], 0.25)
            self.assertEqual(all_rows["cambioP95"], 0.25)

    def test_controls_and_pending_are_distinct(self):
        out = summarize(replica(2), replica(7.75))["base"]["631"]["separacion"]
        self.assertEqual(out["controles"]["n"], 12)
        self.assertAlmostEqual(out["controles"]["pareada"], 5.5 / 6)
        self.assertEqual(out["copia"]["pareada"], 0.5)
        self.assertEqual(out["copia"]["auc"], 0.5)
        self.assertEqual(out["pendiente"]["auc"], 0)

    def test_pooled_and_paired_separation_differ(self):
        rows, cameras = replica(7.75)
        cameras["base"]["631"][1][1] = 6
        res = summarize(replica(2), (rows, cameras))["base"]["631"]["separacion"]
        self.assertEqual(res["detenida"]["pareada"], 1)
        self.assertEqual(res["detenida"]["auc"], 0.75)

    def test_nonfinite_time_and_missing_labels_fail(self):
        rows, cameras = replica(2)
        cameras["base"]["control"][0][0] = np.nan
        with self.assertRaises(ValueError):
            summarize((rows, cameras))
        with self.assertRaises(ValueError):
            summarize((rows[:-1], cameras))
