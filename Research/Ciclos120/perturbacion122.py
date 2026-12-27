"""Prueba de sensibilidad interna por pares en los perfiles del antiguo 119."""

import numpy as np
import torch
from concurrent.futures import ProcessPoolExecutor
from inferir122 import load, infer, folder, ROOT, read, write, load_np, AXIS


def alter(x, name):
    # Perturbación en descriptores de densidad (4 log), no en el crudo ni en los metadatos.
    # Misma norma por ventana. Doce signos opuestos y un cero cambian con la toma.
    rng = np.random.default_rng(12204)
    signs = rng.choice([-1.0, 1.0], len(x))
    slope = np.clip((AXIS - 5) / 2, 0, 1)
    mode = np.ones((len(x), 13))
    if name == "opposite":
        mode = np.stack(
            [rng.permutation([0] + [1] * 6 + [-1] * 6) for _ in range(len(x))]
        ) * np.sqrt(13 / 12)
    if name == "center":
        mode[:, 1:] = 0
        mode[:, 0] = np.sqrt(13)
    offset = signs[:, None, None] * slope[None, :, None] * mode[:, None, :] * 0.10
    assert np.allclose(np.sum(offset**2, 2), 13 * (slope * 0.10) ** 2)
    v = x.copy()
    v[:, :, 193::4] += offset
    assert np.array_equal(v[:, AXIS <= 5], x[:, AXIS <= 5])
    return v


def analyze(name):
    torch.set_num_threads(1)
    directory = folder("119")
    x = np.load(directory / "x.npy")
    t = np.array(
        [r["T"] or -1 for r in read(directory / "rows.json") if r["idx"] is not None]
    )
    p = load_np(directory / "122.npz")
    u = infer(load(), alter(x, name))
    np.savez(
        directory / ("perturb-" + name + ".npz"),
        **{k: v for k, v in u.items() if k != "rgbFamilies"},
    )
    clean = p["direct"].mean(1)
    alt = u["direct"].mean(1)
    delta = abs(clean - alt)
    vote = p["vote"].mean(1)
    other = u["vote"].mean(1)
    positive = t > 0
    slow = t >= 6
    early = AXIS <= 5
    prefix = max(
        float(abs(u[k][:, early] - p[k][:, early]).max())
        for k in ["rgb", "scale", "deficit", "curve"]
    )
    assert prefix < 1.0e-4
    return name, dict(
        profiles=len(x),
        positive=int(positive.sum()),
        slow=int(slow.sum()),
        prefix=prefix,
        meanDateShift=float(delta[positive].mean()),
        slowDateShift=float(delta[slow].mean()),
        overHalf=int((delta[positive] >= 0.5).sum()),
        overHalfSlow=int((delta[slow] >= 0.5).sum()),
        newVotes=int(((other >= 0.5) & (vote < 0.5) & ~positive).sum()),
        lostVotes=int(((other < 0.5) & (vote >= 0.5) & positive).sum()),
        meanVoteShift=float(abs(other - vote).mean()),
    )


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        report = dict(pool.map(analyze, ["common", "opposite", "center"]))
    write(ROOT / "r122/Perturbacion.json", report)
    print(report)
