"""Sensibilidad a sustituciones de canales entre parejas del banco abierto 418."""

import json

import numpy as np
import torch
from inferir414 import net
from lector418 import verify
from metricas418 import read

from capas421 import margin, stages
from datos420 import HERE, Z

GROUPS = {
    "deficit": (0, 3),
    "perfil": (3, 6),
    "color": (6, 18),
    "luz": (18, 23),
    "reloj": (23, 31),
    "ruido": (31, 36),
    "zonas": (36, 49),
    "testigos": (49, 56),
    "exterior": (56, 72),
    "calidad": (72, 80),
    "local": (80, 96),
    "gradientes": (96, 108),
    "restaurado": (108, 124),
}


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def run():
    verify()
    torch.set_num_threads(1)
    x = np.load(Z / "screen.npy")[2880:]
    assert [i for l, h in GROUPS.values() for i in range(l, h)] == list(range(124))
    ids = {r["key"]: j for j, r in enumerate(read())}
    pairs = [
        p
        for p in json.loads((HERE.parent / "Ciclos414/Inversion418.json").read_text())[
            "pairs"
        ]
        if p["fp"]
    ]
    a, b = np.array([[ids[p["key"]], ids[p["control"]]] for p in pairs]).T
    raw = torch.from_numpy(x[np.r_[a, b]])
    changed = raw.roll(len(a), 0)
    samples = {"original": raw, "todo": changed}
    for name, (lo, hi) in GROUPS.items():
        for period, l, r in (("cola", 22, 38), ("completo", 0, 38)):
            v = raw.clone()
            v[:, l:r, lo:hi] = changed[:, l:r, lo:hi]
            samples[name + "_" + period] = v
    for name, keys in [
        ("reloj_gradientes", ["reloj", "gradientes"]),
        ("reloj_gradientes_color", ["reloj", "gradientes", "color"]),
    ]:
        v = raw.clone()
        for key in keys:
            lo, hi = GROUPS[key]
            v[:, 22:, lo:hi] = changed[:, 22:, lo:hi]
        samples[name + "_cola"] = v
    sample = torch.cat(list(samples.values()))
    readings = []
    for j in range(16):
        m = net(j)
        h = list(stages(m, sample))[-1]
        u = margin(m, h).reshape(len(samples), 2, len(a))
        readings.append((u[:, 0] - u[:, 1]).numpy())
    d = np.mean(readings, 0)
    np.testing.assert_allclose(d[0], -d[1], atol=1e-5)
    report = []
    for i, p in enumerate(pairs):
        vals = dict(zip(samples, d[:, i].tolist(), strict=True))
        report.append({"key": p["control"], "margin": vals, "new": p["newFP"]})
        if p["newFP"]:
            print(sorted(vals.items(), key=lambda v: v[1], reverse=True)[:8])
    (HERE / "Canales421.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
