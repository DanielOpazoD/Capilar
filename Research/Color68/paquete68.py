"""Crear un paquete de puntos simulados sin imágenes, rutas, identificadores ni bancos de prueba."""

import json

import numpy as np

from banco68 import HERE, ROOT, SETS, TRAIN, save, sha


def pack():
    items = {}
    groups = {}
    previous = set()
    for name in TRAIN:
        ids = SETS[name]
        assert not previous.intersection(ids)
        previous.update(ids)
        records = json.loads((ROOT / f"{name}.json").read_text())
        n = 8 * len(ids)
        assert len(records) == n
        shapes = {
            "pix": (64, 40, 3),
            "rest": (40, 3),
            "clean": (64, 13, 3),
            "z": (64, 13, 2),
            "g": (64, 6),
        }
        bank = {k: np.zeros((n, *v), dtype="f") for k, v in shapes.items()}
        missing = 0
        for i, seed in enumerate(ids):
            rows = records[8 * i : 8 * i + 8]
            assert all(x["seed"] == seed for x in rows)
            assert [x["case"] for x in rows] == [
                "lento",
                "gemelo",
                "corto",
                "detenido",
                "nulo",
                "activo",
                "lento",
                "gemelo",
            ]
            sl = slice(8 * i, 8 * i + 8)
            m = rows[0]["frames"]
            with (
                np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as f,
                np.load(ROOT / "puntos" / f"{seed}.npz", allow_pickle=False) as p,
            ):
                for k in ("pix", "clean", "g", "z"):
                    value = p[k] if k == "pix" else f[k]
                    if k == "z":
                        value = value[..., 2:]
                    bank[k][sl, :m] = value
                bank["rest"][sl] = p["rest"]
                bank["g"][sl, :, 0] *= p["ok"][:, None]
                missing += int((~p["ok"]).sum())
                np.testing.assert_array_equal(f["clean"][:2], f["clean"][6:])
        assert all(np.isfinite(v).all() for v in bank.values())
        for k, v in bank.items():
            items[name + "_" + k] = v
        groups[name] = dict(hands=len(ids), films=n, missing=missing)
        print(name, groups[name], flush=True)
    p = ROOT / "banco68.npz"
    np.savez_compressed(p, **items)
    save(ROOT / "entrada.json", dict(parts=groups, sha256=sha(p), bytes=p.stat().st_size))
    print(p.name, p.stat().st_size, sha(p), flush=True)


def verify():
    from shutil import copyfile

    import torch

    from red68 import Net

    folder = ROOT / "gpu"
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    for i in range(3):
        p = folder / f"color{i}.npz"
        card = json.loads(p.with_suffix(".json").read_text())
        assert card["index"] == i and card["sha256"] == sha(p) and "RTX PRO 6000" in card["gpu"]
        assert card["program"] == sha(HERE / "entrenar68.py") and card["model"] == sha(
            HERE / "red68.py"
        )
        assert (
            card["input"] == sha(ROOT / "banco68.npz")
            and card["steps"] >= 100
            and card["channels"] == 13
        )
        assert card["selected"] == min(card["history"], key=lambda v: v["verification"])["step"]
        m = Net(i)
        with np.load(p, allow_pickle=False) as w:
            m.load_state_dict({k: torch.from_numpy(v) for k, v in w.items()}, strict=True)
        assert all(torch.isfinite(a).all() for a in m.parameters())
        assert sum(a.numel() for a in m.parameters()) == card["parameters"]
        copyfile(p, out / p.name)
        cards.append(card)
        print(i, card["steps"], card["selected"], card["seconds"])
    save(HERE / "Entrenamiento.json", cards)


if __name__ == "__main__":
    import sys

    if "--verificar" in sys.argv:
        verify()
    else:
        pack()
