"""Exportar únicamente observaciones y predicciones de comparadores congelados."""

import json
import sys
import time
from collections import Counter
from hashlib import sha256
from unittest.mock import patch

import bancos168
import campo168
import datos
import ejecutar173
import explorar168
import numpy as np
from integridad168 import read

from generar import W, d, g, s

ARMS = {"173": s.SETS["173"], "deriva": {"reto": d.SEEDS}, "estres": {"reto": g.SEEDS}}
SIZES = {"173": 10, "deriva": 4, "estres": 8}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, data):
    if path.exists():
        assert read(path) == data, path
        return
    temp = path.with_suffix(".part")
    temp.write_text(
        json.dumps(data, allow_nan=False, ensure_ascii=False, indent=1) + "\n"
    )
    temp.replace(path)


def wait_for(condition):
    deadline = time.monotonic() + 2400
    while not condition():
        if time.monotonic() > deadline:
            raise TimeoutError("Revisar generación y extracción")
        time.sleep(5)


def seal(k):
    root = W / k
    n = SIZES[k] * sum(map(len, ARMS[k].values()))
    wait_for(
        lambda: (
            len(list((root / "raw").glob("*.npz"))) == n
            and not list((root / "raw").glob("*.tmp.npz"))
        )
    )
    if k == "173":
        wait_for(lambda: (root / "ready.json").is_file())
    else:
        if k == "estres":
            wait_for(lambda: len(list((root / "audit").glob("*.json"))) == 96)
        rows = [
            r for seed in ARMS[k]["reto"] for r in read(root / "reto" / f"{seed}.json")
        ]
        assert len(rows) == n
        if k == "estres":
            assert all(6 <= r["T"] < 8 for r in rows[::8])
            # Equilibrio de duraciones, cámaras y contrastes del reto original.
            cells = Counter(
                (r["camera81"], r["tissue81"] > 1, int(12 * (r["T"] - 6)))
                for r in rows[::8]
            )
            assert len(cells) == 96 and set(cells.values()) == {1}
        write(root / "reto.json", rows)
        write(
            root / "ready.json",
            {
                "videos": n,
                "hands": len(ARMS[k]["reto"]),
                "sha256": {"reto.json": digest(root / "reto.json")},
            },
        )
    for name, sha in read(root / "ready.json")["sha256"].items():
        assert digest(root / name) == sha


def prepare(k):
    root = W / k
    seal(k)
    print("Manifiestos verificados", k, flush=True)
    datos.CACHE = bancos168.CACHE = campo168.CACHE = explorar168.CACHE = W
    if not (root / "perfiles.npz").exists():
        with patch.object(datos, "read", lambda file: {k: ARMS[k]}):
            datos.baseline(k)
    rows, x, *_ = campo168.profiles(k)
    assert x.shape == (sum(r["idx"] is not None for r in rows), 38, 244)
    assert np.isfinite(x).all()
    if not (root / "x.npy").exists():
        np.save(root / "tmp.npy", x)
        (root / "tmp.npy").replace(root / "x.npy")
    np.testing.assert_array_equal(x, np.load(root / "x.npy"))
    wait_for(lambda: len(list((W / "bordes" / k).glob("*.json"))) == len(rows))
    print("Perfiles y seguimiento listos", k, flush=True)
    if not (root / "Lecturas.json").exists():
        target = W / "comparadores" / k
        target.mkdir(exist_ok=True, parents=True)
        key = next(t for t, b in bancos168.names.items() if b == k)
        ejecutar173.torch.set_num_threads(1)
        # Sin puntuar métodos. No se entrena ni se abre el candidato.
        with (
            patch.object(ejecutar173, "OUT", target),
            patch.object(
                ejecutar173,
                "measure",
                lambda *args: {
                    "all": {"event": None},
                    "middle": {"event": None},
                    "new": None,
                },
            ),
        ):
            tag = ejecutar173.suffix[k]
            path = target / f"Lecturas{tag}.json"
            if not path.exists():
                ejecutar173.evaluate(key)
            result = read(path)
        assert len(rows) == len(result)
        for row, pred in zip(rows, result, strict=True):
            for col in ("seed", "slot", "idx", "start", "T", "key", "onset"):
                assert row[col] == pred[col]
            assert {"prior166", "event"} <= set(pred)
        write(root / "Lecturas.json", result)
    print("Banco preparado", k, flush=True)


if __name__ == "__main__":
    assert __debug__
    prepare(sys.argv[1])
