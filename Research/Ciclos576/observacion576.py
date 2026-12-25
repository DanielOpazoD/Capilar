"""Una toma con 20 muestras previas y 101 desde la retirada. Todo el cálculo utiliza datos observados."""

from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos576"
N = 101
NT = 20 + N
C = (
    np.array([(u, v) for v in range(-2, 3) for u in range(-2, 3) if u * u + v * v <= 4])
    / 3
)
R = (
    np.array(
        [
            (0, -162),
            (115, -115),
            (162, 0),
            (115, 115),
            (0, 162),
            (-115, 115),
            (-162, 0),
            (-115, -115),
        ]
    )
    / 162
)
PLANE = np.c_[np.ones(13), C] @ np.linalg.pinv(np.c_[np.ones(8), R])
CHANNELS = (20, 40, 46, 60)
D = CHANNELS[-1]


def features(color, texture, pose, mask=None):
    """color [121,21,3]. pose [121,2] rotación corta integrada, grados. No usar etiquetas."""
    assert (
        color.shape == (NT, 21, 3)
        and texture.shape == (NT, 21)
        and pose.shape == (NT, 2)
    )
    # Una avería solo en la cola invalida la segunda decisión, nunca el prefijo.
    if (
        not np.isfinite(color[101:]).all()
        or not np.isfinite(texture[101:]).all()
        or (np.isfinite(pose[:101]).all() and not np.isfinite(pose[101:]).all())
        or (mask is not None and not np.all(mask[101:]))
    ):
        from observacion570 import features as early

        prefix = early(
            color[:101], texture[:101], pose[:101], None if mask is None else mask[:101]
        )
        return np.concatenate([prefix, np.full((20, D), np.nan, dtype=prefix.dtype)])
    assert np.isfinite(color).all() and np.isfinite(texture).all()
    has = np.isfinite(pose).all()
    if not has:
        pose = np.zeros_like(pose)
    if mask is None:
        mask = np.ones(NT, dtype=bool)
    # Restar la referencia en las mismas posiciones. Separar los testigos antes de proyectar.
    x = color - np.median(color[:10], axis=0)
    u = x[:, :13]
    r = x[:, 13:]
    w = u - np.einsum("ij,tjk->tik", PLANE, r)
    tex = texture - np.median(texture[:10], axis=0)
    tex = tex[:, :13] - tex[:, 13:] @ PLANE.T

    def normalized(z):
        amp = np.maximum(-z[20:22].mean(0), 0.16)
        return (1 + z / amp).clip(-2, 2)

    def common(z):
        agg = z.mean(1)
        return [z[:, :, 0], agg, z.std(1), normalized(agg[:, 0:1])]

    def fields(q):
        return [q.mean(1), q.std(1), q[:, 6], q @ C / 3, normalized(q).mean(1)]

    # Ajustar antes de comprimir, validar en los últimos seis instantes del reposo.
    def predict(n):
        design = pose - pose[:n].mean(0)
        mat = design[:n]
        color = w.reshape(NT, -1)
        coeff = np.linalg.solve(
            mat.T @ mat + 0.003 * np.eye(2), mat.T @ (color[:n] - color[:n].mean(0))
        )
        return ((pose - np.median(pose[:10], 0)) @ coeff).reshape(w.shape)

    trial = predict(14)
    reg = predict(20)
    v = w - reg

    def err(z):
        return np.sqrt(np.mean(z[14:20, :, 0] ** 2))

    raw = err(w)
    resid = err(w - trial)
    support = np.sqrt(np.min(np.linalg.eigvalsh(np.cov(pose[:20].T))).clip(0))
    # Los bloques añaden centros, luego testigos, textura y finalmente la fuente inercial.
    constant = np.tile([float(has), support, raw, resid], (NT, 1))
    chunks = [
        *common(u),
        r.mean(1),
        r.std(1),
        *fields(w[:, :, 0]),
        w.mean(1),
        w.std(1),
        normalized(w[:, :, 0]).std(1),
        mask,
        *fields(tex),
        pose - np.median(pose[:10], 0),
        constant,
        reg.mean(1),
        v.mean(1),
        normalized(v[:, :, 0]).mean(1),
        normalized(v[:, :, 0]).std(1),
    ]
    ans = np.column_stack(chunks)[20:]
    assert ans.shape == (N, D) and np.isfinite(ans).all(), ans.shape
    return ans.clip(-5, 5).astype("f")
