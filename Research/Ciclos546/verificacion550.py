"""Controles de integridad y de repetición del lector. No usa archivos locales de entrenamiento."""

import json
from hashlib import sha256
import numpy as np
from evaluar550 import seal, PANELS, replay
from contacto546 import GROUPS, HERE, estimate
from portar550 import portable
from canales547 import maps
from decision550 import evidence, decide
from inferir550 import predict
from comparador550 import indicators
from inferir543 import predict as base
from lector544 import cuts
from sellar544 import verify


def validate():
    assert json.loads((HERE / "Sello550.json").read_text()) == seal()
    verify()
    cloud = json.loads((HERE / "nube/Nube.json").read_text())
    source = json.loads((HERE / "nube/matrices.json").read_text())
    assert cloud["verified"] and source["input"] == cloud["sources"]["input"]
    for k in ["entrena", "verifica"]:
        assert GROUPS[k] == source["seeds"][k]
    assert (
        cloud["sources"]["program"]
        == sha256((HERE / "nube/entrenar550.py").read_bytes()).hexdigest()
    )
    assert (
        cloud["sources"]["model"]
        == sha256((HERE / "train550.py").read_bytes()).hexdigest()
    )
    report = json.loads((HERE / "nube/Restauracion.json").read_text())
    assert not (report["roleDelta"] or report["serviceDelta"] or report["pilotBuckets"])
    for g in PANELS:
        d, a, old, _ = replay(g)
        assert {r["seed"] for r in d.m} == set(GROUPS[g])
        assert len(d.m) == 9 * len(d.ids)
        for h in range(0, len(d.m), 9):
            part = d.m[h : h + 9]
            assert all(
                r["seed"] == part[0]["seed"] and r["post"] == part[0]["post"]
                for r in part
            )
            assert [r["case"] for r in part] == ["llega"] * 3 + ["detenida"] * 3 + [
                "nula"
            ] * 3
        assert np.array_equal(a["old"], old, equal_nan=True)
    print("OK · bancos, muestras, pesos, manifiestos y cierre de nube")


def example(build=False):
    path = HERE / "Control550.npz"
    if build:
        from contacto546 import data

        x, raw, d, meta = data(GROUPS["examen"][0])
        np.savez_compressed(path, x=x, raw=raw, d=d, meta=json.dumps(meta))
    with np.load(path, allow_pickle=False) as f:
        x, raw, d, meta = f["x"], f["raw"], f["d"], json.loads(str(f["meta"]))
    p = estimate(portable(), x, raw, d)
    fitted = maps(x, raw, p)
    pred = predict(fitted)
    prev = np.array([indicators(u, m, v, cuts()) for u, m, v in zip(x, meta, base(x))])
    ev = evidence(fitted, pred, prev, meta)
    cut = json.loads((HERE / "Ajuste550.json").read_text())["cut"]
    _, repeated, *_ = replay("examen")
    for k in ["score", "clock", "hit", "estimate", "old"]:
        np.testing.assert_allclose(
            ev[k], repeated[k][:9], rtol=0, atol=3e-5, equal_nan=True
        )
    np.testing.assert_allclose(
        decide(ev, cut), decide(repeated, cut)[:9], rtol=0, atol=3e-5, equal_nan=True
    )
    print("OK · repetición desde los 169 parches con tres códecs y tres evoluciones")


if __name__ == "__main__":
    import sys

    validate()
    example(sys.argv[1:] == ["build"])
