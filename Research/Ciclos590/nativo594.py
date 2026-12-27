"""Puente de lectura local del protocolo de cámara 570 sin subexposiciones.

La única anotación externa que necesita el lector es el inicio de la retirada.
Perfil, clase, duración y estado del iluminador quedan fuera de las matrices.
"""

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from directa573 import colors
from nativo580 import ERRORS, _clip, _extend, _grid8, _gyro, _observe8, nearest
from observacion576 import features
from serie564 import require

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos590/cuadros"
ARRIVALS = ("llega", "neutra", "contaminada")
CASES = ARRIVALS + (
    "detenida",
    "deriva",
    "sombra",
    "aditiva",
    "giro",
    "rafaga",
    "reflejo",
    "pendiente",
)


def read(doc, release_us):
    """Devuelve z, q, posición y diagnóstico. Una cola inválida deja intactos los 8 s."""
    z = np.full((121, 21, 3), np.nan)
    q = np.full((121, 21), np.nan)
    position = np.full((121, 2), np.nan)
    try:
        require(
            type(release_us) is int and 2_000_000 <= release_us < 40_000_000,
            "Falta el inicio externo",
        )
        short = _clip(doc, release_us + 8_000_000)
        x, _, pose = _observe8(short, release_us)
        t, _, rgb = colors(short)
        ids = _grid8(t, release_us)
        aux = short["auxiliary570"]["samples"]
        texture = np.asarray([aux[i]["texture"] for i in ids], float)
        z[:101], q[:101], position[:101] = rgb[ids], texture, pose[ids]
    except ERRORS as exc:
        return z, q, position, str(exc) or "Captura incompleta"
    try:
        long = _clip(doc, release_us + 10_000_000)
        extended, _ = _extend(long, release_us, x, pose)
        t, _, rgb = colors(long)
        aux = long["auxiliary570"]["samples"]
        tail = nearest(t, release_us + np.arange(81, 101) * 100_000)
        last, _ = _gyro(t, aux, release_us + 10_000_000)
        texture = np.asarray([aux[i]["texture"] for i in tail], float)
        z[101:], q[101:], position[101:] = rgb[tail], texture, last[tail]
    except ERRORS as exc:
        return z, q, position, "Cola auxiliar: " + str(exc)
    if not np.array_equal(features(z, q, position), extended):
        raise RuntimeError("La señal 594 no reproduce el lector 580")
    return z, q, position, None


def _read(item):
    path, release_us = item
    return read(json.loads(path.read_bytes()), release_us)


def _plan(path):
    trials = json.loads((path / "pruebas.json").read_bytes())
    files = {t["file"] for t in trials}
    require(len(files) == len(trials) == 360, "Número de ensayos inesperado")
    require(
        {p.name for p in path.glob("*.json")} == files | {"pruebas.json"},
        "Archivos de ensayo incompletos",
    )
    require(
        Counter(t["kind"] for t in trials) == {**dict.fromkeys(CASES, 32), "copia": 8},
        "Distribución de clases",
    )
    require(
        len({(t["profile"], t["kind"]) for t in trials}) == 360,
        "Clase duplicada en un perfil",
    )
    for profile in range(59400, 59432):
        group = {t["kind"]: t for t in trials if t["profile"] == profile}
        require(set(group) in (set(CASES), set(CASES) | {"copia"}), "Perfil incompleto")
        require(all(t["releaseUS"] == 4_000_000 for t in group.values()), "Retirada")
        require(
            all(1 <= group[k]["d"] < 8 for k in ARRIVALS)
            and 8 < group["pendiente"]["d"] < 10,
            "Ventana de observación",
        )
        if "copia" in group:
            a, b = (path / group[k]["file"] for k in ("llega", "copia"))
            require(a.read_bytes() == b.read_bytes(), "Copia distinguible")
    return trials


def generate(root=ROOT):
    path = Path(root) / "camara594"
    trials = _plan(path)
    with ProcessPoolExecutor(4) as pool:
        obs = pool.map(
            _read, [(path / t["file"], t["releaseUS"]) for t in trials], chunksize=4
        )
        z, q, pos, errors = zip(*obs, strict=True)
    rows = []
    for t, err in zip(trials, errors, strict=True):
        arrives = t["kind"] in ARRIVALS
        rows.append(
            {
                "id": t["file"],
                "grupo": t["profile"],
                "caso": "llega" if arrives else t["kind"],
                "verdad": t["d"] if arrives else None,
                "variante": t["kind"],
                "luz": t["lamp"],
                "quieta": t["rest"],
                "fallo": err,
            }
        )
    np.savez(Path(root) / "senales594.npz", z=z, q=q, position=pos)
    (Path(root) / "plan594.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    print(
        f"Ensayos {len(rows)} · prefijo válido {np.isfinite(np.asarray(z)[:, :101]).all((1, 2, 3)).sum()} · completos {errors.count(None)}"
    )
    print("Motivos de rechazo", Counter(e for e in errors if e))


def samples(root=ROOT):
    """Itera todas las filas, incluidos los rechazos. La verdad nunca entra en read()."""
    root = Path(root)
    rows = json.loads((root / "plan594.json").read_bytes())
    with np.load(root / "senales594.npz", allow_pickle=False) as data:
        z, q, pose = (data[k] for k in ("z", "q", "position"))
    require(
        z.shape == (360, 121, 21, 3)
        and q.shape == (360, 121, 21)
        and pose.shape == (360, 121, 2),
        "Dimensiones del banco",
    )
    for r, a, b, c in zip(rows, z, q, pose, strict=True):
        yield r["id"], r["grupo"], r["caso"], r["verdad"], a, b, c


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", nargs="?", type=Path, default=ROOT)
    generate(parser.parse_args().base)
