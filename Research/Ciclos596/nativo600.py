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
from nativo594 import ARRIVALS, read
from nativo594 import CASES as PREVIOUS_CASES
from serie564 import require

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos596"
CASES = (*PREVIOUS_CASES, "mixta")
BANKS = {"piloto": (60000, 16), "swift": (60100, 48)}


def _read(item):
    path, release_us = item
    return read(json.loads(path.read_bytes()), release_us)


def _plan(path, name):
    start, profiles = BANKS[name]
    size = 12 * profiles + profiles // 4
    trials = json.loads((path / "pruebas.json").read_bytes())
    files = {t["file"] for t in trials}
    require(len(files) == len(trials) == size, "Número de ensayos inesperado")
    require(
        {p.name for p in path.glob("*.json")} == files | {"pruebas.json"},
        "Archivos de ensayo incompletos",
    )
    require(
        Counter(t["kind"] for t in trials)
        == {**dict.fromkeys(CASES, profiles), "copia": profiles // 4},
        "Distribución de clases",
    )
    require(
        len({(t["profile"], t["kind"]) for t in trials}) == size,
        "Clase duplicada en un perfil",
    )
    for profile in range(start, start + profiles):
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


def generate(name, base=ROOT):
    root = Path(base) / name
    path = Path(root) / "camara600"
    trials = _plan(path, name)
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
    np.savez(Path(root) / "senales600.npz", z=z, q=q, position=pos)
    (Path(root) / "plan600.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    print(
        f"Ensayos {len(rows)} · prefijo válido {np.isfinite(np.asarray(z)[:, :101]).all((1, 2, 3)).sum()} · completos {errors.count(None)}"
    )
    print("Motivos de rechazo", Counter(e for e in errors if e))


def samples(name, base=ROOT):
    """Itera todas las filas, incluidos los rechazos. La verdad nunca entra en read()."""
    root = Path(base) / name
    _, profiles = BANKS[name]
    size = 12 * profiles + profiles // 4
    rows = json.loads((root / "plan600.json").read_bytes())
    with np.load(root / "senales600.npz", allow_pickle=False) as data:
        z, q, pose = (data[k] for k in ("z", "q", "position"))
    require(
        len(rows) == size
        and z.shape == (size, 121, 21, 3)
        and q.shape == (size, 121, 21)
        and pose.shape == (size, 121, 2),
        "Dimensiones del banco",
    )
    for r, a, b, c in zip(rows, z, q, pose, strict=True):
        yield r["id"], r["grupo"], r["caso"], r["verdad"], a, b, c


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=tuple(BANKS))
    parser.add_argument("base", nargs="?", type=Path, default=ROOT)
    args = parser.parse_args()
    generate(args.name, args.base)
