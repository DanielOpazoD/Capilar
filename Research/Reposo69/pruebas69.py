"""Comprobar decisiones aisladas, censura, video recortado y futuro alterado."""

import sys

import numpy as np
import torch
from capas66 import save, sha

from banco69 import HERE, ROOT
from banco_lectura69 import read
from confirmar69 import FRESH, proposal
from decision69 import decide
from lector_b69 import LectorB69
from red69 import lab_a
from reposo69 import decode


def check():
    torch.set_num_threads(3)
    np.testing.assert_allclose(
        lab_a(torch.tensor([[1.0, 0.0, 0.0], [0.5, 0.5, 0.5]])).numpy().ravel(),
        [80.0925, 0.0],
        atol=0.002,
    )
    reader = LectorB69()
    sentinel = {"t90": 3.5, "onset": 12.0, "at": 20.0}
    assert reader.medir(None, None, previo=sentinel) is sentinel
    assert reader.medir(None, None, previo=None) is None
    assert reader.candidato(None, None, previo=sentinel) is sentinel
    names = list(FRESH) if "--segunda" in sys.argv else ["piloto", "examen", "replica"]
    counts = {
        "checked": 0,
        "matched": 0,
        "maxClockDifference": 0.0,
        "issuedA": 0,
        "issuedB": 0,
        "prefix": 0,
        "future": 0,
        "tests": [],
    }
    for name in names:
        meta = read(ROOT / f"{name}.json")
        votes = read(ROOT / f"{name}-votos.json")
        for j, (r, v) in enumerate(zip(meta, votes, strict=True)):
            item = v["nuevo"]
            a = decide(item, reader.rule)[0]
            e = proposal(item, reader.rule)[0]
            if a is None and j not in (0, 1, 3, 4, 5):
                continue
            path = ROOT / name / "clips" / (r["key"] + ".mp4")
            assert sha(path) == r["sha"]
            t, x = decode(path)
            res = reader.observar(t, x)
            counts["checked"] += 1
            true_event = res["event"]
            assert (true_event is None) == (e is None)
            if e:
                np.testing.assert_allclose(
                    [true_event[k] for k in ("t90", "onset", "at")],
                    [e[k] for k in ("t90", "onset", "at")],
                    atol=1 / 30,
                )
                counts["issuedB"] += 1
            if a:
                event = decide(res["vote"], reader.rule)[0]
                # Ejecución individual en CPU frente al registro por lotes en Metal.
                diff = abs(event["t90"] - a["t90"])
                counts["maxClockDifference"] = max(diff, counts["maxClockDifference"])
                assert diff < 1 / 30
                counts["issuedA"] += 1
            counts["matched"] += 1
            if "seg" not in res:
                continue
            seg = res["seg"]
            assert seg["stop"] - seg["start"] <= 10.0 and seg["before"] <= r["pre"] + 0.000001
            need = np.searchsorted(t, seg["stop"] - 1.0e-7) + 1

            def verify(stamps, frames):
                output = reader.observar(stamps, frames)
                assert output["event"] == true_event
                np.testing.assert_allclose(output["points"]["rest"], res["points"]["rest"], atol=1.0e-5)
                np.testing.assert_allclose(output["vote"]["models"], res["vote"]["models"], atol=1.0e-5)

            verify(t[:need], x[:need])
            counts["prefix"] += 1
            changed = np.concatenate([x[:need], np.broadcast_to(255 - x[0], (60, 80, 48, 3))])
            times = np.r_[t[:need], t[need - 1] + np.arange(1, 61) / 30]
            verify(times, changed)
            counts["future"] += 1
            if j == 0:
                assert reader.observar(t[: need - 15], x[: need - 15])["event"] is None
                assert reader.observar(t, x, touch=[0.0, 0.0])["event"] is None
        counts["tests"].append(name)
        print(name, counts, flush=True)
    save(HERE / ("PruebasB.json" if "--segunda" in sys.argv else "Pruebas.json"), counts)


if __name__ == "__main__":
    check()
