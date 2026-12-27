"""Observaciones pasivas de Directa 570. Ninguna trayectoria latente se usa en la lectura."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from observacion576 import PLANE, C, features
from optica590 import observe

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos596"
BLOCKS = {
    "entrena": (5960000, 3072),
    "verifica": (5964000, 320),
    "ajuste": (5965000, 432),
    "optico": (5966000, 640),
    "camara": (5967000, 640),
    "dificil": (5968000, 640),
    "externo": (5969000, 320),
    "replica": (5990000, 640),
}
CUT = 20


def spatial(z, q, pos):
    base = observe(z, q, pos)[:, :20]
    a = z - np.median(z[:14], 0)
    w = a[:, :13] - np.einsum("ij,tjk->tik", PLANE, a[:, 13:])
    # Desplazamiento en coordenadas de tejido y cambios perpendiculares al color inicial.
    w = w[20:]
    axis = w[:3].mean((0, 1))
    axis /= max(0.12, np.linalg.norm(axis))
    along = w @ axis
    orth = w - along[:, :, None] * axis
    # Cada zona conserva su escala estimada en el primer intervalo visible.
    scale = along[:2].mean(0).clip(0.18, 4.0)
    local = along / scale
    g = local @ C / 3
    core = local[:, [2, 5, 6, 7, 10]].mean(1)
    # Diferencia de campo de textura frente a la proyección de testigos.
    tex = q - np.median(q[:14], 0)
    texture = tex[20:, :13] - tex[20:, 13:] @ PLANE.T
    pose = (
        (pos[20:] - pos[:20].mean(0)) if np.isfinite(pos).all() else np.zeros((101, 2))
    )
    extra = np.c_[
        local.mean(1),
        local.std(1),
        g,
        core - local.mean(1),
        orth.mean(1)[:, :2],
        np.sqrt((orth**2).mean((1, 2))),
        texture @ C / 3,
        pose,
    ]
    assert extra.shape == (101, 12)
    return np.c_[base, extra].clip(-9, 9).astype("f")


def capture(z, q, pos):
    if not (np.isfinite(z[:101]).all() and np.isfinite(q[:101]).all()):
        return np.zeros((101, 32), "f"), np.full((101, 60), np.nan, "f")
    prior = features(z, q, pos)
    if not (np.isfinite(z).all() and np.isfinite(q).all()):
        return np.zeros((101, 32), "f"), prior
    return spatial(z, q, pos), prior


def pack(arg):
    seed, name = arg
    from desafio594 import family as transfer
    from fisica590 import family as optical

    from dominio596 import family as camera

    train = name in ("entrena", "verifica")
    rand = np.random.default_rng([596, seed])
    phone = rand.random() < 0.56
    hard = rand.random() < 0.30
    if name in ("camara", "optico", "dificil"):
        if name != "dificil":
            phone = name == "camara"
        hard = name == "dificil"
    fam = (
        transfer(seed)
        if name in ("externo", "alterna")
        else (camera if phone else optical)(seed, shift=hard)
    )
    assert len(fam) == 8 and fam[0][0] == "llega" and fam[-1][0] == "pendiente"
    rows = [
        {
            "id": f"{seed}.{i}",
            "grupo": seed,
            "caso": t[0],
            "verdad": float(t[1]) if i == 0 else None,
        }
        for i, t in enumerate(fam)
    ]
    x = np.stack([spatial(*t[3:6]) for t in fam])
    if train:
        lab = np.stack(
            [np.r_[float(i == 0), t[1], t[2]] for i, t in enumerate(fam)]
        ).astype("f")
    else:
        lab = np.stack([features(*t[3:6]) for t in fam])
    if name in ("externo", "alterna"):
        return x, lab, None, None, rows
    from profesor596 import active

    light, bright = active(seed, fam)
    return x, lab, light, bright, rows


def generate(name):
    if name in ("piloto", "swift"):
        from nativo600 import samples

        rows = []
        xx = []
        bb = []
        for key, g, k, d, z, q, pos in samples(name):
            a, b = capture(z, q, pos)
            xx.append(a)
            bb.append(b)
            rows.append(
                {
                    "id": str(key),
                    "grupo": int(g),
                    "caso": k,
                    "verdad": float(d) if k == "llega" else None,
                }
            )
        data = {"x": np.stack(xx), "prior": np.stack(bb)}
    else:
        start, n = BLOCKS[name]
        with ProcessPoolExecutor(6) as pool:
            batch = list(
                pool.map(
                    pack, ((i, name) for i in range(start, start + n)), chunksize=6
                )
            )
        x, b, l, h, meta = zip(*batch, strict=True)
        rows = [r for fam in meta for r in fam]
        data = {"x": np.concatenate(x), "prior": np.concatenate(b)}
        if l[0] is not None:
            data.update(light=np.concatenate(l), bright=np.concatenate(h))
    assert np.isfinite(data["x"]).all()
    np.savez(WORK / f"{name}.npz", **data)
    (WORK / f"{name}.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    for k in sys.argv[1:]:
        generate(k)
