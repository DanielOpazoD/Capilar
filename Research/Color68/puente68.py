"""Comparar estimadores de tiempo con las manos de combinación de 67. Exclusivamente desarrollo."""

import numpy as np
import torch
from banco67 import ROOT as OLD
from inferir67 import fingerprint
from relevo67 import read
from trayectoria67 import clock

from banco68 import ROOT, save
from inferir68 import groups, load, predict
from muestras68 import observe


def material():
    meta = read(OLD / "puente.json")
    assert read(OLD / "pred/puente.json") == fingerprint()
    for _, seed, group in groups(meta):
        with (
            np.load(OLD / f"puente/{seed}.npz", allow_pickle=False) as f,
            np.load(OLD / f"pred/{seed}.npz", allow_pickle=False) as a,
        ):
            xy = np.load(OLD / f"anclas/{seed}.npy", allow_pickle=False)
            values = [
                observe(x, z, q, clock(len(x), r["fps"]), pos)
                for x, z, q, r, pos in zip(f["rgb"], a["z"], a["q"], group, xy, strict=True)
            ]
        np.savez(
            ROOT / "puntos" / f"{seed}.npz", **{k: np.stack([r[k] for r in values]) for k in values[0]}
        )
    save(ROOT / "puente.json", meta)
    torch.set_num_threads(2)
    predict("puente", load())


if __name__ == "__main__":
    material()
