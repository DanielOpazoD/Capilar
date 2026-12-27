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
import ejecutar173 as historic
import torch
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


def one_thread():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)


def historical(bank, k, rows, x):
    """Mismas dependencias y lotes que el 173, hasta los relojes 136 y 154."""
    historic.verify()
    policy = bancos168.policy154()
    key = next(t for t, b in bancos168.names.items() if b == k)
    datos.CACHE = bancos168.CACHE = campo168.CACHE = explorar168.CACHE = bank
    observed = x.copy()
    observed[:, :, :172] = 0
    _, m, f, o = historic.screen(observed, historic.policy148())
    n = historic.infer(observed, False, False)
    risk, conflict = historic.uncertain(observed, f["persistent"])
    rr, a, sat = historic.films(key)
    assert [r["key"] for r in rr] == [r["key"] for r in rows]
    np.testing.assert_array_equal(observed[:, :, 172:], a.x[:, :, 172:])
    v = historic.infer134(historic.nets134(), a.x)
    old, _, last = historic.summarize(historic.legacy(a, sat), v, a.x)
    sel, _ = historic.decide(n, m, f, risk, old["previous"], policy["gate"], conflict)
    h = historic.infer140(observed, True, False)
    z = historic.infer146(observed, True, False)
    proj = historic.infer(observed, True, False)
    for name in n:
        np.testing.assert_array_equal(n[name], proj[name])
    previous, _ = historic.finish(sel, a.start, old, h, z, o, proj, policy["clock"])
    for r in rr:
        i = r["idx"]
        r.update(
            last=last[i] if i is not None else r["origin"],
            prior154=previous[i] if i is not None else None,
            diagnostic=dict(anatomy=historic.find(k, r["key"]))
            if i is not None
            else {},
        )
    return rr


def prepare(k):
    root = W / k
    seal(k)
    print("Manifiestos verificados", k, flush=True)
    datos.CACHE = bancos168.CACHE = campo168.CACHE = explorar168.CACHE = W
    if not (root / "perfiles.npz").exists():
        with (
            patch.object(datos, "read", lambda file: {k: ARMS[k]}),
            patch.object(torch, "set_num_threads", lambda n: None),
        ):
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
        result = historical(W, k, rows, x)
        assert len(rows) == len(result)
        for row, pred in zip(rows, result, strict=True):
            for col in ("seed", "slot", "idx", "start", "T", "key", "onset"):
                assert row[col] == pred[col]
            assert {"last", "prior154", "diagnostic"} <= set(pred)
            if row["idx"] is not None:
                assert "accepted" in pred["diagnostic"]["anatomy"]
        write(root / "Lecturas.json", result)
    print("Banco preparado", k, flush=True)


if __name__ == "__main__":
    assert __debug__
    one_thread()
    prepare(sys.argv[1])
