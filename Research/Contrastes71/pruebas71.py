"""Aislamiento de películas, lectores, ventanas temporales, signos y rutas de servicio."""

from unittest.mock import patch

import banco69
import banco70
import cv2 as cv
import numpy as np
import torch
from bandas70 import quantile
from capas66 import save, sha
from confirmar69 import FRESH

from banco71 import HERE, ROOT, SETS, TEST
from controles71 import CAP
from inferir71 import predict
from lector71 import Lector71
from lotes71 import load_observations, table
from politica71 import decide
from red71 import Net, loss


class Cut:
    def __init__(self, path, stop, reverse):
        self.cap = CAP(path)
        self.stop = stop
        self.reverse = reverse

    def __getattr__(self, k):
        return getattr(self.cap, k)

    def read(self):
        ok, frame = self.cap.read()
        if not ok or self.cap.get(cv.CAP_PROP_POS_MSEC) / 1000 <= self.stop + 1.0e-7:
            return ok, frame
        if self.reverse:
            return True, 255 - frame
        return False, None


def splits():
    keys = [
        s
        for ids in [*SETS.values(), *banco69.SETS.values(), *FRESH.values(), *banco70.SETS.values()]
        for s in ids
    ]
    assert len(keys) == len(set(keys))
    assert quantile(range(1, 145)) == 131
    return len(keys)


def smoke():
    from paquete71 import teacher

    torch.set_num_threads(2)
    x, _ = load_observations("piloto", SETS["piloto"][:1])
    y = teacher(("piloto", SETS["piloto"][0]))
    args = [torch.from_numpy(v).float() for v in (x, y["label"], y["truth"])]
    torch.manual_seed(7171)
    for i in range(3):
        m = Net(i).eval()
        out = m(args[0])
        for j in (1, 2, 3, 9):
            assert torch.all(out[j].diff(dim=1) >= 0)
        for k, w in enumerate(m(args[0][1:2])):
            torch.testing.assert_close(out[k][1:2], w, atol=1e-5, rtol=1e-5)
        sig = loss(m, *args)
        assert torch.isfinite(sig)
        sig.backward()
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters())
        lab = args[1].clone()
        lab[lab[:, 1] == 0, 2] = 100.0
        torch.testing.assert_close(loss(m, args[0], lab, args[2]), sig)
    print("Modelos, signos, reloj enmascarado y particiones", splits())


def check():
    torch.set_num_threads(2)
    actor = Lector71()
    sentinel = dict(t90=4.0, at=8.0, onset=3.0)
    assert (
        actor.medir(None, None, previo=None) is None
        and actor.medir(None, None, previo=sentinel) is sentinel
    )
    assert actor.candidato(None, None, previo=sentinel) is sentinel
    log = dict(
        disjoint=splits(), compared=0, issued=0, cut=0, future=0, early=0, maxDifference=0.0, groups={}
    )
    x, _ = load_observations("piloto", SETS["piloto"][:2])
    pred = predict(actor.models71, x)
    rev = predict(actor.models71, x[::-1].copy())
    for v, w in zip(pred, reversed(rev), strict=True):
        for k in ("d", "g", "m", "t", "camera", "alternatives"):
            np.testing.assert_allclose(v[k], w[k], atol=2.0e-5)
    bad = x.copy()
    bad[0, 0, 0, 1] = np.nan
    try:
        predict(actor.models71, bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Aceptar NaN")
    for name in TEST:
        n = log["compared"]
        for i, (r, prior, p, _) in enumerate(table(name)):
            event, _ = decide(p["reference"], p["signal"], p["trial"], actor.rules71)
            if not event and i >= 6 and (p["trial"] is None or log["compared"] - n >= 16):
                continue
            path = ROOT / name / "clips" / (r["key"] + ".mp4")
            assert sha(path) == r["sha"]
            z = actor.analizar(path, previo=prior)
            assert bool(z["extra"]) == bool(event and not prior)
            if prior:
                assert z["event"] is prior
            if not z.get("trial"):
                assert not event
                continue
            assert z["seg"]["before"] <= r["pre"] + 1.0e-6
            for key in ("z", "d", "g", "t", "m", "camera"):
                np.testing.assert_allclose(z["trial"][key], p["trial"][key], atol=0.0015)
            if event and not prior:
                log["issued"] += 1
                dt = abs(z["extra"]["t90"] - event["t90"])
                assert dt < 1.0 / 30
                log["maxDifference"] = max(log["maxDifference"], dt)
            log["compared"] += 1
            end = z["seg"]["stop"]
            for reverse in (False, True):
                with patch.object(cv, "VideoCapture", lambda path: Cut(path, end, reverse)):
                    u = actor.analizar(path, previo=prior)
                assert u["event"] == z["event"]
                for k in ("m", "d", "g", "t", "camera", "alternatives"):
                    np.testing.assert_allclose(u["trial"][k], z["trial"][k], atol=1e-6)
                log["future" if reverse else "cut"] += 1
            with patch.object(cv, "VideoCapture", lambda path: Cut(path, end - 0.5, False)):
                assert actor.analizar(path)["event"] is None
            log["early"] += 1
        log["groups"][name] = log["compared"] - n
    assert min(log["groups"].values()) >= 16
    save(HERE / "Pruebas.json", log)
    print(log)


if __name__ == "__main__":
    import sys

    smoke()
    if "--local" not in sys.argv:
        check()
