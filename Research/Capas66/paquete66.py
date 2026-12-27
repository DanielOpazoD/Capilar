"""Importar exclusivamente pesos con huellas de entrada y programa comprobadas."""

import json
import shutil
import sys

import torch

from capas66 import HERE, ROOT, save, sha
from inferir66 import WEIGHTS, load


def verify():
    inputs = {
        k: sha(p)
        for k, p in [
            ("program", HERE / "entrenar66.py"),
            ("model", HERE / "red66.py"),
            ("input", ROOT / "banco66.npz"),
        ]
    }
    WEIGHTS.mkdir(exist_ok=True)
    data = []
    for k in range(3):
        p = ROOT / "gpu" / f"capas{k}.npz"
        r = json.loads(p.with_suffix(".json").read_text())
        assert (
            r["index"] == k and r["sha256"] == sha(p) and all(r[key] == v for key, v in inputs.items())
        )
        assert r["train"] == 512 and r["validation"] == 64 and r["channels"] == 7 and r["steps"] >= 100
        assert r["selected"] == min(r["history"], key=lambda row: row["verification"])["step"]
        assert "RTX PRO 6000" in r["gpu"]
        model = load(k, "cpu", p.parent)
        assert r["parameters"] == sum(v.numel() for v in model.parameters())
        assert all(torch.isfinite(a).all() for a in model.parameters())
        shutil.copyfile(p, WEIGHTS / p.name)
        print(k, r["steps"], r["selected"], r["seconds"], flush=True)
        data.append(r)
    save(HERE / "Entrenamiento.json", data)


def report():
    timing = json.loads((ROOT / "gpu/timing.json").read_text())
    assert (ROOT / "nube/restored.ok").exists()
    charges = 0.006 / 60 * timing["build"] + (0.00036522 + 20 * 0.000018 + 80 * 0.000002) * sum(
        a["jobs"] * a["client"] for a in timing["stages"]
    )
    save(HERE / "Nube.json", dict(restored=True, computeEstimateUSD=charges, **timing))


if __name__ == "__main__":
    if "--informe" in sys.argv:
        report()
    else:
        verify()
