"""Auditoría secundaria del color. Solo se ejecuta una vez publicada la decisión de la ronda."""

import sys
from importlib import import_module
import numpy as np
import torch
from campo96 import ROOT, CACHE, read, write, truth, path, profiles, sha
from motor96 import inference, fixed
from reglas90 import prob
from motor import observations


def test(k):
    root = ROOT / f"r{k}"
    read(root / "Pares.json")
    sources = [k, "estres"] if k == 101 else [k]
    data = {}
    for source in sources:
        rr, x, v, prior = profiles(source)
        rec = [r for r in rr if r["idx"] is not None]
        gt, g = truth(source, rec)
        ref = x[:, :, 133:172]
        with np.load(path(source) / "perfiles.npz") as f:
            rgb = f["rgb"].astype("f")
            raw = (rgb[:, 1:, :13, :3] - rgb[:, :1, :13, :3]).reshape(
                len(x), 38, 39
            ) / 16
        a = observations(rr, x, v, prior)
        masks = {
            "all": np.ones(gt.shape, bool),
            "active": gt > 0.1,
            "near": (gt > 0.07) & (gt < 0.13),
            "late": gt <= 0.1,
        }
        slots = np.array([r["slot"] for r in rec])
        if source == "estres":
            for j, name in enumerate(["clean", "light", "motion", "both"]):
                masks[name] = np.broadcast_to((slots // 2 == j)[:, None], gt.shape)
        else:
            for j, name in [(4, "null"), (8, "glint"), (9, "tint")]:
                masks[name] = np.broadcast_to((slots == j)[:, None], gt.shape)

        def errors(pred):
            e = 16.0 * np.abs(pred - g).mean(2)
            return {
                key: float(e[mask].mean()) if mask.any() else None
                for key, mask in masks.items()
            }

        stats = {
            "raw": errors(raw),
            "outer": errors(ref),
            "flat": errors(np.zeros_like(g)),
        }
        index = {(r["seed"], r["slot"]): r["idx"] for r in rec}
        pairs = (
            [(0, 1), (2, 3), (4, 5), (6, 7)]
            if source == "estres"
            else [(0, 1), (2, 3), (2, 8), (2, 9)]
        )
        for model in range(96, 101) if k == 101 else [k]:
            nets, _, module = fixed(model)
            cache = CACHE / "101" / f"temporal-{model}.npz"
            if source == 101 and cache.is_file():
                with np.load(cache) as f:
                    assert f["keys"].tolist() == [r["key"] for r in rec]
                    assert f["stamp"].item() == sha(ROOT / f"r{model}/Sello.json")
                    z, c = f["z"], f["c"]
            else:
                z, d, c, h, *_ = inference(module, nets, a)
            vote = prob(z)[:, :, 0].mean(1)
            order = {}
            for i, j in pairs:
                ids = [
                    (q, index[s, j])
                    for (s, m), q in index.items()
                    if m == i and (s, j) in index
                ]
                order[str(j)] = dict(
                    n=len(ids), wins=sum(int(vote[p] > vote[q]) for p, q in ids)
                )
            err = errors(np.median(c, axis=1))
            print(
                source,
                model,
                "MAE RGB bruto, periferia, plano y red",
                *[
                    round(r["all"], 3)
                    for r in [stats["raw"], stats["outer"], stats["flat"], err]
                ],
                "orden",
                order,
                flush=True,
            )
            stats[str(model)] = dict(
                errors=err,
                order=order,
                families=[errors(c[:, i : i + 3].mean(1)) for i in range(0, 12, 3)],
                votes={
                    str(i): float(vote[slots == i].mean()) for i in np.unique(slots)
                },
            )
            if k == 101 and model == 96:
                np.savez_compressed(
                    CACHE / "101" / f"curvas-{source}.npz",
                    keys=[r["key"] for r in rec],
                    target=g,
                    raw=raw,
                    outer=ref,
                )
            if k == 101:
                np.save(
                    CACHE / "101" / f"curvas-{source}-{model}.npy", np.median(c, axis=1)
                )
        data[str(source)] = stats
    write(root / "Color.json", data)


if __name__ == "__main__":
    torch.set_num_threads(1)
    test(int(sys.argv[1]))
