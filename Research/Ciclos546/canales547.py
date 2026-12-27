"""Fotometría local sin denominador final. Los canales se evalúan por separado."""

import numpy as np

# Los 169 centros se agregan en 49 vecindades contiguas, sin huecos ni doble conteo.
INDEX = np.array([0, 0, 1, 1, 2, 2, 3, 4, 4, 5, 5, 6, 6])
CELL = (INDEX[:, None] * 7 + INDEX).ravel()
K = np.eye(49, dtype="f")[CELL].T
K /= K.sum(1, keepdims=True)
STEPS = np.arange(5, 66, 2)
F = 451


def quality(a):
    """Margen fotométrico sobre la media del parche, no un recuento de píxeles recortados."""
    return np.minimum((a - 9) / 16, (250 - a) / 12).clip(0, 1)


def relative(x, raw):
    c = raw[:, STEPS, :, :3]
    ref = x[:, STEPS, 75:99].reshape(*c.shape[:2], 8, 3)
    logs = np.log(np.maximum(c, 8))
    shaft = np.log(np.maximum(ref, 8))

    # Selección a 0,53–0,6 s y comprobación de la misma pareja en cada lectura.
    def centered(log, q):
        a = q[:, 2:4].min(1, keepdims=True)
        return log - log[:, 2:4].mean(1, keepdims=True), np.minimum(a, q)

    local, q = centered(logs, quality(c))
    external, p = centered(shaft, quality(ref))
    support = p.sum(2, keepdims=True)
    drift = (external * p).sum(2, keepdims=True) / support.clip(0.001)
    q *= np.minimum(support / 3, 1)
    return ((local - drift) * 22).clip(-5, 5), q, drift[:, :, 0]


def maps(x, raw, fixed):
    d, q, drift = relative(x, raw)
    w = fixed[:, None, :, 2:]
    # Evitar cambios de población en el tiempo. Los pesos de la huella están congelados.
    # El modelo recibe también cuánta señal fiable queda en cada canal.
    pool = K @ np.concatenate([d * q * w, q * w], axis=-1)
    base = K @ np.concatenate(
        [fixed[:, :, :2] * fixed[:, :, 2:], fixed[:, :, 2:]], axis=-1
    )
    base = np.broadcast_to(base[:, None], pool.shape[:3] + (3,))
    loc = np.concatenate([pool, base], -1).reshape(len(x), len(STEPS), 441)
    valid = (x[:, STEPS, 140:141] > 0).astype("f")
    aux = np.concatenate(
        [drift * 16, x[:, STEPS, 132:137], x[:, STEPS, 145:146], valid], -1
    )
    out = np.concatenate([loc, aux], -1).clip(-5, 5) * valid
    assert out.shape == (len(x), 31, F) and np.isfinite(out).all()
    return out.astype("f")
