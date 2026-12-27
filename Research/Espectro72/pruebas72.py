"""Relectura del archivo original, cambios futuros y caducidad del plazo."""

from unittest.mock import patch

import cv2 as cv
import numpy as np
import torch
from capas66 import save, sha
from pruebas71 import Cut

from banco72 import HERE, ROOT, SETS, TEST
from inferir72 import predict
from lector72 import Lector72
from lotes72 import fresh_inputs, table
from politica72 import decide


def test():
    torch.set_num_threads(2)
    actor = Lector72()
    keep = dict(t90=4.0, onset=2.0, at=7.0)
    assert actor.medir(None, None, previo=keep) is keep and actor.medir(None, None, previo=None) is None
    assert actor.candidato(None, None, previo=keep) is keep
    log = dict(compared=0, issued=0, cut=0, future=0, early=0, maxDifference=0.0, groups={}, protected=0)
    x, _ = fresh_inputs("piloto", SETS["piloto"][:2])
    a = predict(actor.models72, x)
    b = predict(actor.models72, x[::-1].copy())
    for v, w in zip(a, reversed(b), strict=True):
        for k in v:
            np.testing.assert_allclose(v[k], w[k], atol=2.0e-5)
    x[0, 0, 0, 0] = np.nan
    try:
        predict(actor.models72, x)
    except ValueError:
        pass
    else:
        raise AssertionError("Aceptar NaN")
    for name in TEST:
        n = log["compared"]
        for i, (r, prior, p, h) in enumerate(table(name)):
            e, _ = decide(p["reference"], p["signal"], p["trial"], h, actor.rules72)
            if not e and i >= 6 and (h is None or log["compared"] - n >= 16):
                continue
            path = ROOT / name / "clips" / (r["key"] + ".mp4")
            assert sha(path) == r["sha"]
            z = actor.analizar(path, previo=prior)
            assert bool(z["extra"]) == bool(e and not prior)
            if prior:
                assert z["event"] is prior
                log["protected"] += 1
                continue
            assert bool(h) == bool(z.get("spectral"))
            if not h:
                continue
            assert z["seg"]["before"] <= r["pre"] + 1e-6
            for k in h:
                np.testing.assert_allclose(h[k], z["spectral"][k], atol=0.0015)
            if e:
                log["issued"] += 1
                dt = abs(e["t90"] - z["extra"]["t90"])
                assert dt < 1 / 30
                log["maxDifference"] = max(log["maxDifference"], dt)
            log["compared"] += 1
            end = z["seg"]["stop"]
            for mode in (False, True):
                with patch.object(cv, "VideoCapture", lambda path: Cut(path, end, mode)):
                    u = actor.analizar(path)
                assert u["event"] == z["event"]
                for k in h:
                    np.testing.assert_allclose(u["spectral"][k], z["spectral"][k], atol=1e-6)
                log["future" if mode else "cut"] += 1
            with patch.object(cv, "VideoCapture", lambda path: Cut(path, end - 0.5, False)):
                assert actor.analizar(path)["extra"] is None
            log["early"] += 1
        log["groups"][name] = log["compared"] - n
        print(name, log["groups"][name])
    assert min(log["groups"].values()) >= 16
    save(HERE / "Pruebas.json", log)
    print(log)


if __name__ == "__main__":
    test()
