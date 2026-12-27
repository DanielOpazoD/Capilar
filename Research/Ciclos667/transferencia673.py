"""Volver a las tres exposiciones de 665 y a las imágenes Swift, sin reajuste."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

from evaluar671 import HERE, WORK, infer, table, weights
from reloj673 import apply, interval

PREV = WORK.parent / "ciclos660"


def subset(item):
    from banco630 import _simulate

    start, seed, ids = item
    rows, _, data, tone, drift = _simulate((start, seed))
    result = []
    for i, cam, t in ids:
        assert rows[i]["grupo"] == seed and rows[i]["verdad"] == t
        result.append(
            (
                {"base": data["z"], "tono": tone, "deriva": drift}[cam][i],
                data["q"][i],
                data["pos"][i],
            )
        )
    return tuple(np.stack(v) for v in zip(*result, strict=True))


def restore():
    groups = {}
    for stage in (664, 665):
        with (PREV / f"Predicciones{stage}.csv").open() as fh:
            for r in csv.DictReader(fh):
                if r["663C"] and r["caso"] == "llega":
                    g = int(r["grupo"])
                    groups.setdefault(g, []).append(
                        (r["origen"], r["condicion"], float(r["T90"]), float(r["663C"]))
                    )
    jobs = []
    meta = []
    for seed, group in groups.items():
        jobs.append(
            (
                seed // 100000 * 100000 + 50000,
                seed,
                [(0, row[1], row[2]) for row in group],
            )
        )
        meta.extend([(seed, *row) for row in group])
    with ProcessPoolExecutor(6) as pool:
        for i in range(0, len(jobs), 128):
            values = list(pool.map(subset, jobs[i : i + 128], chunksize=4))
            yield tuple(np.concatenate(v) for v in zip(*values, strict=True)), meta
    with (PREV / "PrediccionesSwift664.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    labels = json.loads((PREV / "swift664.json").read_bytes())
    assert len(rows) == len(labels) and all(
        a["id"] == b["id"] for a, b in zip(rows, labels, strict=True)
    )
    chosen = [i for i, r in enumerate(rows) if r["663C"] and r["caso"] == "llega"]
    meta.extend(
        [
            (
                int(rows[i]["perfil"]),
                "Swift",
                "Swift",
                float(rows[i]["T90"]),
                float(rows[i]["663C"]),
            )
            for i in chosen
        ]
    )
    with np.load(PREV / "swift664/raw00000.npz") as raw:
        yield tuple(raw[key][chosen] for key in ("z", "q", "pos")), meta


def main():
    torch.set_num_threads(1)
    nets = weights(HERE / "nube/pesos")
    pred = []
    for inputs, meta in restore():
        pred.append(infer(nets, *inputs)[1])
    pred = np.concatenate(pred)
    f, g, c, t, old = map(np.array, zip(*meta, strict=True))
    assert len(old) == len(pred) and np.isfinite(old).all()
    np.savez(WORK / "hist673.npz", f=f, g=g, c=c, t=t, old=old, pred=pred)
    card = json.loads((HERE / "Ajuste673.json").read_text())["modelos"]["mapas"]
    new = apply(old, pred, card)
    rows = []
    for group in ["histórico", "general", "otrasLuces", "copias", "Swift"]:
        mask = g != "Swift" if group == "histórico" else g == group
        if not mask.any():
            continue
        for camera in ["todas", *np.unique(c[mask])]:
            sel = mask if camera == "todas" else mask & (c == camera)
            before = np.abs(old[sel] - t[sel])
            after = np.abs(new[sel] - t[sel])
            diff, lo, hi = interval(t[sel], f[sel], old[sel], new[sel])
            rows.append(
                {
                    "grupo": group,
                    "camara": camera,
                    "cifras": sel.sum(),
                    "aciertosAntes": (before < 0.5).sum(),
                    "aciertosAhora": (after < 0.5).sum(),
                    "ganados": ((before >= 0.5) & (after < 0.5)).sum(),
                    "perdidos": ((before < 0.5) & (after >= 0.5)).sum(),
                    "errorAntes": before.mean(),
                    "errorAhora": after.mean(),
                    "delta": diff,
                    "p025": lo,
                    "p975": hi,
                }
            )
    table(WORK / "Transferencia673.csv", rows)


if __name__ == "__main__":
    main()
