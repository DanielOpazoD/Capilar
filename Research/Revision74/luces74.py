"""Conservar el registro de señales aunque el filtro espectral de 72 se abstenga."""

from unittest.mock import patch

import cv2 as cv
import numpy as np
from capas66 import save
from paquete71 import sensors
from perturbar72 import Lighting, reader
from textura71 import extract


def work(job):
    home, r, mode, group = job
    path = home / "clips" / (r["key"] + ".mp4")
    key = mode + "-" + r["key"]
    dest = home.parent / group
    out = dest / (key + ".json")
    if out.exists():
        return
    with patch.object(cv, "VideoCapture", lambda p: Lighting(p, mode, r)):
        row = reader().analizar(path)
        z = dict(
            key=key,
            seed=r["seed"],
            mode=mode,
            case=r["case"],
            old=row["event"],
            trial=row.get("trial"),
        )
        if "obs" in row:
            obs = row["obs"]
            x = sensors(
                extract(path, row["seg"], row["points"])[None], obs["clean"], obs["vis"]
            )
            np.save(out.with_suffix(".npy"), x[0], allow_pickle=False)
            z.update(reference=row["vote"], signal=row["signal"])
    save(out, z)
