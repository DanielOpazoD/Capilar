"""Reproducir el lector anterior sin tocar sus pesos. Los exámenes de 67 se usan para regresión."""

import sys
from unittest.mock import patch

import leer65
import numpy as np
from banco67 import ROOT as OLD
from estabilidad67 import OFFSETS, protect
from evidencias67 import features
from inferir67 import fingerprint
from relevo67 import POLICY, apply, manifest, proposals, read, reader
from trayectoria67 import clock

from banco68 import HERE, ROOT, SETS, TEST, save, sha
from muestras68 import observe

HISTORY = ("desarrollo67", "historico")


def prior(r):
    if r["zonas"]["seconds"] is None:
        return None
    return dict(t90=r["zonas"]["seconds"], at=r["at"], onset=r["onset"])


def history(name):
    rows = []
    ref = []
    (ROOT / "puntos").mkdir(exist_ok=True)
    for source in ["ajuste"] if name == "desarrollo67" else ["examen", "camara", "replica"]:
        check = read(OLD / f"{source}-conservadas.json")
        meta = read(OLD / f"{source}.json")
        assert read(OLD / f"pred/{source}.json") == fingerprint()
        for i in range(0, len(meta), 6):
            batch = meta[i : i + 6]
            seed = batch[0]["seed"]
            assert all(r["seed"] == seed for r in batch)
            for row, v in zip(batch, check[i : i + 6], strict=True):
                assert row["key"] == v["key"] and row["sha"] == v["sha"]
                rows.append(dict(row, source=source))
                ref.append(dict(key=row["key"], event=prior(v)))
            with (
                np.load(OLD / source / f"{seed}.npz", allow_pickle=False) as f,
                np.load(OLD / "pred" / f"{seed}.npz", allow_pickle=False) as a,
            ):
                xy = np.load(OLD / "anclas" / f"{seed}.npy", allow_pickle=False)
                values = [
                    observe(x, z, q, clock(len(x), r["fps"]), pos)
                    for x, z, q, r, pos in zip(f["rgb"], a["z"], a["q"], batch, xy, strict=True)
                ]
                np.savez(
                    ROOT / "puntos" / f"{seed}.npz",
                    **{k: np.stack([r[k] for r in values]) for k in values[0]},
                )
    save(ROOT / f"{name}.json", rows)
    save(ROOT / f"{name}-previo.json", ref)


def cases(name):
    if name in HISTORY:
        history(name)
        return
    if name == "factores":
        # Estudio diagnóstico. Someter todas las pruebas de este grupo a la nueva vía por sí sola.
        ref = [dict(key=r["key"], event=None) for r in read(ROOT / "factores.json")]
        save(ROOT / "factores-previo.json", ref)
        return
    cfg = read(POLICY)
    assert cfg["sources"] == manifest()
    stamp = read(ROOT / f"puntos/{name}.json")
    assert stamp["tracker"] == fingerprint() and stamp["code"] == sha(HERE / "muestras68.py")
    data = reader()
    with patch.object(leer65, "ROOT", ROOT):
        meta, events, *_ = leer65.decode_bank(name)
    records = []
    for i, seed in enumerate(SETS[name]):
        with (
            np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as f,
            np.load(ROOT / "red" / f"{seed}.npz", allow_pickle=False) as a,
            np.load(ROOT / "puntos" / f"{seed}.npz", allow_pickle=False) as p,
        ):
            frames, z, q, xy = f["rgb"], a["z"], a["q"], p["xy"]
        cols = meta[6 * i : 6 * i + 6]
        assert all(c["seed"] == seed for c in cols)
        inputs = [
            (x, points, global_, clock(len(x), c["fps"]))
            for x, points, global_, c in zip(frames, z, q, cols, strict=True)
        ]

        def items(j, delta):
            return dict(observation=features(*inputs[j], aligned=xy[j], shift=delta))

        center = proposals([items(j, 0.0) for j in range(6)], data)
        for j, (c, v) in enumerate(zip(cols, center, strict=True)):
            e = events[i * 6 + j]
            if e is None and apply(None, v, cfg["rule"]):
                other = proposals([items(j, d) for d in OFFSETS], data)
                e = protect(v, other, cfg["rule"])
            records.append(
                dict(
                    key=c["key"],
                    event=None if e is None else {k: float(e[k]) for k in ("t90", "at", "onset")},
                )
            )
    assert len(records) == len(meta)
    save(ROOT / f"{name}-previo.json", records)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name in (*TEST, "factores", "historico"):
            assert (HERE / "Politica.json").exists()
        cases(name)
        print(name, "referencia terminada", flush=True)
