"""Separar cambios de decisión entre dispositivos de los causados por el nuevo lector."""

import json

import numpy as np

from banco653 import CAMERAS, CONFIRM, EXAM, WORK, rows


def run(work=WORK):
    model = json.loads((work / "Adopcion659.json").read_bytes())["actual"]
    changes = []
    for split in (*EXAM, *CONFIRM):
        for camera in CAMERAS:
            key = split + camera
            data = rows(key)
            truth = np.array([r["verdad"] or np.nan for r in data])
            with np.load(work / f"{key}_cpu.npz", allow_pickle=False) as v:
                batch, cpu, mask = v["batch"], v["cpu"], v["mask"]
                ix = [list(v["names"]).index(x) for x in ("648S", model)]
            old, new = batch[:, ix], cpu[:, ix]
            flip = np.isfinite(old) != np.isfinite(new)
            hit = (abs(old - truth[:, None]) < 0.5) != (abs(new - truth[:, None]) < 0.5)
            if np.any(
                np.isnan(truth) & mask & np.isnan(new[:, 0]) & np.isfinite(new[:, 1])
            ):
                raise ValueError("Hay una alarma nueva en la lectura individual")
            for i in np.flatnonzero((flip | hit).any(axis=1)):

                def times(a, i=i):
                    return {
                        k: float(t) if np.isfinite(t) else None
                        for k, t in zip(("648S", model), a[i], strict=True)
                    }

                changes.append(
                    {
                        "serie": key,
                        "id": data[i]["id"],
                        "caso": data[i]["caso"],
                        "T90": data[i]["verdad"],
                        "lote": times(old),
                        "individual": times(new),
                    }
                )
    (work / "Transiciones659.json").write_text(
        json.dumps(changes, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run()
