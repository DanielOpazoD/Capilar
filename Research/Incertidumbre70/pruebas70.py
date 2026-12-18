"""Paridad del adaptador local, separación de particiones y censura prospectiva."""

import banco69
import numpy as np
import torch
from capas66 import save, sha
from confirmar69 import FRESH
from reposo69 import decode

from banco70 import HERE, ROOT, SETS, TEST
from bandas70 import quantile
from inferir70 import predict
from lector70 import Lector70
from lotes70 import table
from politica70 import decide


def splits():
    from seguridad70 import IDS

    sections = [IDS, *banco69.SETS.values(), *FRESH.values(), *SETS.values()]
    keys = [item for group in sections for item in group]
    assert len(keys) == len(set(keys))
    assert quantile(range(1, 145)) == 131
    try:
        quantile(range(2))
    except ValueError:
        pass
    else:
        raise AssertionError("Fallo de tamaño mínimo")
    return len(keys)


def check():
    torch.set_num_threads(2)
    actor = Lector70()
    sentinel = {"t90": 4.0, "at": 8.0, "onset": 3.0}
    assert actor.medir(None, None, previo=None) is None
    assert actor.medir(None, None, previo=sentinel) is sentinel
    assert actor.candidato(None, None, previo=sentinel) is sentinel
    log = dict(
        disjoint=splits(),
        matched=0,
        issued=0,
        cut=0,
        future=0,
        early=0,
        missing=0,
        delta=0.0,
        groups={},
    )
    for name in TEST:
        start = log["matched"]
        for j, (r, _, row) in enumerate(table(name)):
            event, why = decide(row["reference"], row["signal"], actor.policy)
            if not event and j >= 6:
                continue
            movie = ROOT / name / "clips" / (r["key"] + ".mp4")
            assert sha(movie) == r["sha"]
            t, x = decode(movie)
            z = actor.observar(t, x)
            p = z.get("proposal")
            assert bool(p) == bool(event)
            if event:
                log["issued"] += 1
                assert abs(p["t90"] - event["t90"]) <= 1 / 30
                log["delta"] = max(abs(p["t90"] - event["t90"]), log["delta"])
            if not row["signal"] or not z.get("signal"):
                assert not event
                log["missing"] += 1
                continue
            log["matched"] += 1
            assert z["seg"]["before"] <= r["pre"] + 1e-6
            n = np.searchsorted(t, z["seg"]["stop"] - 1.0e-7) + 1

            def verify(stamps, frames):
                out = actor.observar(stamps, frames)
                assert out["event"] == z["event"]
                np.testing.assert_allclose(out["signal"]["g"], z["signal"]["g"], atol=1.0e-6)
                np.testing.assert_allclose(out["signal"]["t"], z["signal"]["t"], atol=1.0e-6)

            verify(t[:n], x[:n])
            log["cut"] += 1
            verify(
                np.r_[t[:n], t[n - 1] + np.arange(1, 61) / 30],
                np.concatenate([x[:n], np.broadcast_to(255 - x[0], (60, 80, 48, 3))]),
            )
            log["future"] += 1
            assert actor.observar(t[: n - 15], x[: n - 15])["event"] is None
            log["early"] += 1
            if j == 0:
                assert actor.observar(t, x, touch=[0.0, 0.0])["event"] is None
                bad = {k: a.copy() for k, a in z["obs"].items()}
                bad["ref"][:] = np.nan
                try:
                    predict(actor.ensemble, bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Debe rechazar entradas no finitas")
                for axis in ("g", "d", "t"):
                    f = z["intervals"][axis]
                    assert f["hi"] >= f["lo"] >= 0
        log["groups"][name] = log["matched"] - start
    print(log)
    save(HERE / "Pruebas.json", log)


if __name__ == "__main__":
    check()
