"""Prueba independiente de ordenación de pares completos, también fuera del filtro de 69–70."""

import sys

import numpy as np
import torch
from capas66 import save
from lotes72 import read
from paquete71 import sensors

from banco73 import HERE, ROOT, TEST
from inferir73 import load, predict


def raw(folder, name):
    rows = read(folder / (name + ".json"))
    indices = read(folder / "puntos" / name / "index.json")["rows"]
    assert [r["key"] for r in rows] == [r["key"] for r in indices]
    waves = []
    for i in range(0, len(rows), 6):
        seed = rows[i]["seed"]
        with np.load(folder / "puntos" / name / f"{seed}.npz", allow_pickle=False) as f:
            waves.append(sensors(f["native"][:, 0], f["clean"][:, 0], f["vis"][:, 0]))
    return rows, indices, np.concatenate(waves)


def compare(folder, nets, group):
    data = []
    for name in TEST:
        rs, obs, x = raw(folder, name)
        available = set(
            np.load(folder / f"lectura-{name}.npz", allow_pickle=False)["keys"].tolist()
        )
        index = []
        for i in range(0, len(rs), 6):
            for j in (i, i + 2):
                a, b = rs[j : j + 2]
                assert a["T"] and not b["T"] and a["seed"] == b["seed"]
                if obs[j]["nuevo"] == obs[j + 1]["nuevo"] == "ok":
                    index.append(j)
        batch = x[np.array([[j, j + 1] for j in index]).flatten()]
        out = np.concatenate(
            [
                predict(nets, batch[i : i + 64], stress=False)[:, 0]
                for i in range(0, len(batch), 64)
            ]
        )
        for n, i in enumerate(index):
            d = rs[i]
            a, b = out[n * 2 : n * 2 + 2]
            data.append(
                (
                    name,
                    d["seed"],
                    d["T"],
                    d["mode"],
                    d["key"] in available,
                    rs[i + 1]["key"] in available,
                    a[:, 0] - b[:, 0],
                    float(np.median(a[:, 1:3])) - d["T"],
                )
            )
    cards = read(HERE / "Entrenamiento.json")

    def report(rows):
        if not rows:
            return dict(pairs=0)
        margins = np.stack([r[6] for r in rows])
        errors = np.abs([r[7] for r in rows])
        delta = np.mean(margins, 1)

        def correct(cols):
            return int(np.sum(np.mean(margins[:, cols], 1) > 0))

        return dict(
            pairs=len(rows),
            hands=len(set(r[1] for r in rows)),
            correct=int(np.sum(delta > 0)),
            tied=int(np.sum(delta == 0)),
            correctByFamily={
                k: correct([j for j, c in enumerate(cards) if c["family"] == k])
                for k in sorted({c["family"] for c in cards})
            },
            correctByNetwork=(margins > 0).sum(0).tolist(),
            maeIfForced=float(np.mean(errors)),
            hitsIfForced=int(np.sum(errors < 0.50)),
        )

    return {
        k: report([r for r in data if fun(r)])
        for k, fun in {
            "all": lambda r: True,
            "access": lambda r: r[4] and r[5],
            "noAccess": lambda r: not r[4],
            "early": lambda r: r[2] < 7.5,
            "late": lambda r: r[2] >= 7.5,
            "noRebound": lambda r: r[3] != "rebote",
            "rebound": lambda r: r[3] == "rebote",
        }.items()
    }


if __name__ == "__main__":
    torch.set_num_threads(3)
    models = load()
    for group in sys.argv[1:]:
        if group != "control":
            from politica73 import check

            check()
        p = compare(ROOT / ("control" if group == "control" else ""), models, group)
        save(HERE / ("Pares-" + group + ".json"), p)
        print(group, p["all"], flush=True)
