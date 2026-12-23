"""Banco independiente de 384–388 con las mismas condiciones que la ronda 382."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build" / "ciclos384" / "banco"
GROUPS = {
    "examen": range(30401001, 30401021),
    "replica": range(30402001, 30402021),
    "estres": range(30404001, 30404101),
}


def cache(tag):
    if tag not in GROUPS:
        raise ValueError(tag)
    return ROOT if tag == "estres" else ROOT / "prueba"


def inputs(tag):
    """Tres escenarios de luz, con las mismas posiciones que read(tag)."""
    import numpy as np

    with np.load(cache(tag) / f"inputs_{tag}.npz", allow_pickle=False) as f:
        return {k: (f[k + "_x"], f[k + "_v"]) for k in ("std", "minus", "plus")}


def profiles(tag):
    """Observaciones previas a las redes, cotejadas sin usar desenlaces."""
    import numpy as np

    rows = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
    digest = sha256("".join(r["key"] + r["sha"] for r in rows).encode()).hexdigest()
    with np.load(ROOT / f"perfil_{tag}.npz", allow_pickle=False) as f:
        assert f["proof"].item() == digest
        return {k: f[k] for k in f if k != "proof"}


def read(*tags):
    """Lectura para evaluación tras fijar el nuevo modelo. Incluye etiquetas."""
    result = []
    for tag in tags or GROUPS:
        cache(tag)
        rr = json.loads((ROOT / "prueba" / f"salida_{tag}.json").read_text())
        reference = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
        for r, w in zip(rr, reference, strict=True):
            assert r["tag"] == tag and r["key"] == w["key"] and r["sha"] == w["sha"]
        result.extend(rr)
    return result


def verify_identity():
    """Excluye solapamientos con las 6.944 observaciones de 370, 370R, 376 y 382."""
    import csv

    fields = ("key", "seed", "sha")
    new = {name: set() for name in fields}
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            rr = json.loads((ROOT / f"meta/{seed}.json").read_text())
            assert len(rr) == (2 if tag == "estres" else 16)
            for r in rr:
                assert int(r["seed"]) == seed
                for name in fields:
                    new[name].add(str(r[name]))
    assert len(new["key"]) == 840 and len(new["seed"]) == 140
    prior = Path(__file__).resolve().parent.parent
    for filename, n in (
        ("Ciclos366/Evaluacion370.csv", 4744),
        ("Ciclos366/Confirmacion370R.csv", 520),
        ("Ciclos372/Evaluacion376.csv", 840),
        ("Ciclos378/Evaluacion382.csv", 840),
    ):
        with (prior / filename).open() as f:
            for i, old in enumerate(csv.DictReader(f), 1):
                assert all(old[k] not in new[k] for k in fields)
            assert i == n


def renderer():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = ROOT
    s.init()


def extract():
    import capturar354

    capturar354.B = ROOT
    capturar354.init()


def activate():
    import banco366

    banco366.B = ROOT
    banco366.SETS = GROUPS


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren las comprobaciones de identidad")
    for folder in ("clips", "meta", "base", "fotos"):
        (ROOT / folder).mkdir(exist_ok=True, parents=True)
    mode = sys.argv[1]
    if mode == "render":
        import escenas366 as s

        with ProcessPoolExecutor(10, initializer=renderer) as pool:
            for tag, seeds in GROUPS.items():
                fn = s.factorial362.create if tag == "estres" else s.banco354.make
                for k in pool.map(fn, seeds):
                    print(k, flush=True)
    elif mode == "capture":
        import capturar354
        import serie342

        verify_identity()
        serie342.B = ROOT
        serie342.SETS = GROUPS
        with ProcessPoolExecutor(10, initializer=extract) as pool:
            for tag in GROUPS:
                jobs = [
                    pool.submit(capturar354.process, (m, x))
                    for x in serie342.jobs(tag)
                    for m in ("fotos", "base")
                ]
                for i, f in enumerate(as_completed(jobs)):
                    f.result()
                    if i % 60 == 0:
                        print(tag, i, flush=True)
    elif mode == "profiles":
        activate()
        import banco360
        import observabilidad360 as o
        import torch

        from explorar368 import render
        from intermedio368 import process
        from revision370 import verify

        verify()
        verify_identity()
        torch.set_num_threads(1)
        banco360.SETS = GROUPS
        o.B = ROOT
        with ProcessPoolExecutor(5, initializer=o.init) as pool:
            for tag in GROUPS:
                q = dict(pool.map(o.extract, o.jobs(tag)))
                (ROOT / f"calidad_{tag}.json").write_text(
                    json.dumps(q, allow_nan=False)
                )
                process(tag)
                render(tag)
                print(tag, "ok", flush=True)
    else:
        raise ValueError(mode)
