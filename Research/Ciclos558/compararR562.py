"""Sellar la réplica antes de abrir sus 96 manos. Una sola evaluación por toma a los ocho segundos."""

import json
import sys

import numpy as np

from decision561 import decide
from evaluar562 import boot, score, take
from lecturas561 import measure, panel
from memoria562 import test
from nuevos562 import R
from paneles558 import HERE, WORK
from secuencia560 import CUTS, digest, limits
from sellar562 import verify

S = HERE / "SelloR562.json"
C = HERE / "CiegoR562.json"


def manifest():
    verify()
    return {
        p: digest(HERE / p)
        for p in [
            "Sello562.json",
            "Ciego562.json",
            "Examen562.npz",
            "Replica562.md",
            "bancoR562.py",
            "nuevos562.py",
            "memoria562.py",
            "CursoR562.npz",
            "TiempoR562.npz",
            "AjusteR562.json",
            "compararR562.py",
        ]
    }


def save():
    assert not S.exists() and not C.exists()
    S.write_text(json.dumps(manifest(), indent=2) + "\n")


def blind():
    assert not C.exists()
    assert manifest() == json.loads(S.read_text())
    hashes = {}
    for group in R:
        d, z = panel(group)
        seq = []
        for c in CUTS:
            seq.append(measure(d, z, limits(d, c)))
        e = seq[-1]
        path = WORK / f"{group}.npz"
        np.savez_compressed(path, **e, **decide(e), **test(seq), hands=d["hands"])
        hashes[group] = digest(path)
        print(group, hashes[group], flush=True)
    C.write_text(json.dumps(dict(sello=digest(S), hashes=hashes), indent=2) + "\n")


def reveal():
    from referencia562 import truth
    from secuencia560 import setdata

    cfg = json.loads(C.read_text())
    assert manifest() == json.loads(S.read_text()) and digest(S) == cfg["sello"]
    assert set(cfg["hashes"]) == set(R)
    out = []
    for group, h in cfg["hashes"].items():
        path = WORK / f"{group}.npz"
        assert digest(path) == h
        e = dict(np.load(path, allow_pickle=False))
        t = truth(setdata(group), 8, sealed=True)
        np.testing.assert_array_equal(t["seed"], e["hands"])
        out.append(dict(**e, **t, group=np.repeat(group, len(t["y"]))))
    np.savez_compressed(
        HERE / "ExamenR562.npz",
        **{k: np.concatenate([v[k] for v in out]) for k in out[0]},
    )


def summarize():
    e = dict(np.load(HERE / "ExamenR562.npz", allow_pickle=False))
    out = {}
    assert len(e["y"]) == 864 and len(set(e["seed"])) == 96
    for group in [*R, "total"]:
        d = e if group == "total" else take(e, e["group"] == group)
        visible = d["visible"]
        slow = visible & (d["y"] >= 6)
        scores = {k: score(d, k) for k in ["original", "pred", "predR"]}

        def forced(use):
            return {
                k: dict(
                    mae=float(np.mean(abs(d[k][use] - d["y"][use]))),
                    ok=int((abs(d[k][use] - d["y"][use]) < 0.5).sum()),
                    n=int(use.sum()),
                )
                for k in ("raw556", "estimate", "memory")
            }

        comp = dict(
            d,
            raw556=d["estimate"],
            estimate=d["memory"],
            original=d["pred"],
            pred=d["predR"],
        )
        x = out[group] = dict(
            puntos=scores,
            forzadas=forced(visible),
            lentas=forced(slow),
            ic=boot(comp, True),
            constante7=float(np.mean(abs(d["y"][slow] - 7))),
        )
        print(
            group,
            x["lentas"],
            [(u["aciertos"], u["fp"], u["errorGrande"]) for u in scores.values()],
        )
    (HERE / "ResultadosR562.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    for step in sys.argv[1:]:
        {"sellar": save, "ciego": blind, "abrir": reveal, "tabla": summarize}[step]()
