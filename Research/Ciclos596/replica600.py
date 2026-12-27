"""Confirmación pasiva Swift con perfiles inéditos y sin importar modelos.

Desde Research/Ciclos596, ejecutar con el mismo Python de cuadros600.sh
después de generar piloto y swift. Requiere Xcode sobre Apple Silicon.
Con --check se verifica un banco existente sin escribir archivos.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / f"Ciclos{n}") for n in (590, 576, 570, 564)]
import numpy as np

import nativo600
from banco596 import WORK, capture

NAME = "confirmacion"
START, COUNT = 60200, 32
DEST = WORK / NAME


def changed(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Fuente de partida inesperada en {old}")
    return s.replace(old, new)


def render():
    # Se conservan la escena, la semilla por perfil y el calendario originales.
    # Solo cambian el número de perfiles y su desplazamiento en la rama de examen.
    swift = (HERE / "Banco600.swift").read_text()
    swift = changed(
        swift, "let size = exam ? 48 : 16", f"let size = exam ? {COUNT} : 16"
    )
    swift = changed(
        swift, "let begin = exam ? 100 : 0", f"let begin = exam ? {START - 60000} : 0"
    )
    script = (HERE / "cuadros600.sh").read_text()
    script = changed(script, 'cd "$(dirname "$0")"', 'cd "$REPLICA_ROOT"')
    script = changed(script, '"$root/Banco600.swift"', '"$REPLICA_SOURCE"')
    script = changed(script, "for name in piloto swift; do", f"for name in {NAME}; do")
    script = changed(script, '% "$name" >', '% "swift" >')
    script = changed(script, '  "$P" -B nativo600.py "$name" "$base"', "")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Banco600.swift"
        path.write_text(swift)
        subprocess.run(
            ["bash", "-s", "--", str(WORK)],
            input=script,
            env=dict(os.environ, REPLICA_ROOT=str(HERE), REPLICA_SOURCE=str(path)),
            text=True,
            check=True,
        )


def check():
    import pruebas600n

    pruebas600n.BANKS = nativo600.BANKS
    os.environ["CAPILAR_CUADROS600"] = str(WORK)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(pruebas600n.Native)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():
        raise ValueError("Integridad o separación de captura")
    seen, groups = set(), set()
    for name in nativo600.BANKS:
        rows = json.loads((WORK / name / "plan600.json").read_bytes())
        ids = {r["id"] for r in rows}
        profiles = {r["grupo"] for r in rows}
        if len(ids) != len(rows) or seen & ids or profiles & groups:
            raise ValueError("Identificadores solapados")
        seen.update(ids)
        groups.update(profiles)
    old = WORK.parent / "ciclos590/cuadros"
    if (old / "plan594.json").exists():
        past = json.loads((old / "plan594.json").read_bytes())
        if any(r["id"] in seen or r["grupo"] in groups for r in past):
            raise ValueError("Solapamiento de identificadores con 594")
        prior = {
            sha256((old / "camara594" / r["id"]).read_bytes()).digest() for r in past
        }
        current = {
            sha256((DEST / "camara600" / r["id"]).read_bytes()).digest()
            for r in json.loads((DEST / "plan600.json").read_bytes())
        }
        if prior & current:
            raise ValueError("Solapamiento de capturas con 594")
        print(f"Sin coincidencias con {len(past)} registros 594")


def export():
    xx, priors, meta = [], [], []
    for key, g, k, d, z, q, pos in nativo600.samples(NAME, WORK):
        x, prior = capture(z, q, pos)
        xx.append(x)
        priors.append(prior)
        meta.append({"id": key, "grupo": g, "caso": k, "verdad": d})
    x, prior = np.stack(xx), np.stack(priors)
    if (
        not np.isfinite(x).all()
        or x.shape != (392, 101, 32)
        or prior.shape != (392, 101, 60)
    ):
        raise ValueError("Formato incompatible con el banco 596")
    with (WORK / f"{NAME}.npz").open("xb") as fd:
        np.savez(fd, x=x, prior=prior)
    with (WORK / f"{NAME}.json").open("x") as fd:
        json.dump(meta, fd, allow_nan=False)
    print(NAME, len(meta), flush=True)


def verify_export():
    annotated = json.loads((DEST / "plan600.json").read_bytes())
    rows = json.loads((WORK / f"{NAME}.json").read_bytes())
    expected = [{k: a[k] for k in ("id", "grupo", "caso", "verdad")} for a in annotated]
    if rows != expected:
        raise ValueError("Se perdieron filas o cambió su orden")
    with np.load(WORK / f"{NAME}.npz", allow_pickle=False) as arrays:
        if set(arrays.files) != {"x", "prior"}:
            raise ValueError("Canales adicionales")
        x, prior = arrays["x"], arrays["prior"]
    for i, (_, _, _, _, z, q, pose) in enumerate(nativo600.samples(NAME, WORK)):
        a, b = capture(z, q, pose)
        np.testing.assert_array_equal(x[i], a)
        np.testing.assert_array_equal(prior[i], b)
    print(
        f"{len(rows)} registros íntegros, {sum(bool(a['fallo']) for a in annotated)} pérdidas conservadas"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    nativo600.BANKS = {**nativo600.BANKS, NAME: (START, COUNT)}
    if args.check:
        check()
        verify_export()
        sys.exit(0)
    if not all((WORK / name / "plan600.json").exists() for name in ("piloto", "swift")):
        raise FileNotFoundError("Faltan los dos bancos iniciales de cuadros600.sh")
    if DEST.exists() or any(
        (WORK / (NAME + suffix)).exists() for suffix in (".json", ".npz")
    ):
        raise FileExistsError("Salida de confirmación ya existente")
    render()
    nativo600.generate(NAME, WORK)
    check()
    export()
    verify_export()
