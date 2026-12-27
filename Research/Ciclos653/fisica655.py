"""Contrastes físicos por toma en las 21 zonas de Directa 570. Solo NumPy."""

import numpy as np

# (0, ±1/3), (±1/3, 0) y el centro en el orden de observacion576.C.
_INNER = (2, 5, 6, 7, 10)
_OUTER = (0, 1, 3, 4, 8, 9, 11, 12)
_AXES = ("noise", "full", "rg", "chroma", "core", "edge")
_FIELDS = ("cross", "at8", "end", "slope", "scatter", "rebound")
FIELDS = tuple(f"{a}_{k}" for a in _AXES for k in _FIELDS) + (
    "amplitude",
    "snr",
    "preNoise",
    "ringDisagreement",
    "ringChange",
    "orthEarly",
    "orthLate",
    "orthExcess",
    "orthStep",
    "orthPeak",
    "orthTurn",
    "rgEnd",
    "bgEnd",
    "greenEnd",
    "radialEnd",
    "radialSpread",
    "textureEnd",
    "textureCorr",
    "motionCorr",
    "motionRMS",
    "hasPose",
    "valid",
)
WIDTH = len(FIELDS)


def _smooth(x):
    """Promedio centrado de 5 muestras con extensión constante en los extremos."""
    a = np.concatenate((x[:, :1], x[:, :1], x, x[:, -1:], x[:, -1:]), axis=1)
    return (a[:, :-4] + a[:, 1:-3] + a[:, 2:-2] + a[:, 3:-1] + a[:, 4:]) / 5


def _norm(x):
    return np.sqrt(np.sum(x * x, axis=-1))


def _corr(x, y):
    x = x - x.mean(1, keepdims=True)
    y = y - y.mean(1, keepdims=True)
    return (x * y).sum(1) / (_norm(x) * _norm(y) + 1e-7)


def _project(x, ref):
    """Déficit relativo según una dirección de color fija tras la retirada."""
    return (x * ref).sum(-1) / np.maximum((ref * ref).sum(-1), 1e-5)


def _cross(curve, amplitude):
    # Primera entrada en <=10 % que se sostiene en al menos 4 de 5 instantes.
    # 10,1 se reserva para un cruce no demostrado dentro del registro.
    low = curve <= 0.10
    run = sum(low[:, i : i + 97].astype(np.int8) for i in range(5))
    passed = low[:, :97] & (run >= 4)
    index = passed.argmax(1)
    j = index[:, None]
    before = np.take_along_axis(curve, np.maximum(j - 1, 0), axis=1)[:, 0]
    after = np.take_along_axis(curve, j, axis=1)[:, 0]
    delay = ((0.1 - after) / np.maximum(before - after, 1e-6)).clip(0, 1)
    t = np.maximum(index - delay, 0.0) * 0.1
    return np.where(passed.any(1) & (amplitude > 0.035), t, 10.1)


def _block(z, q, pos):
    ok = np.isfinite(z).all((1, 2, 3)) & np.isfinite(q).all((1, 2))
    z = np.nan_to_num(z.astype(float, copy=False)).clip(-64, 64)
    q = np.nan_to_num(q.astype(float, copy=False)).clip(-64, 64)
    # Cada pareja opuesta anula toda pendiente espacial lineal. Una mediana
    # entre parejas descarta la contaminación de un único testigo periférico.
    z -= z[:, :20].mean(1, keepdims=True)
    pair = 0.5 * (z[:, :, 13:17] + z[:, :, 17:21])
    ordered = np.sort(pair, axis=2)
    bg = 0.5 * (ordered[:, :, 1] + ordered[:, :, 2])
    inner = z[:, :, _INNER].mean(2) - bg
    outer = z[:, :, _OUTER].mean(2) - bg
    center = (5 * inner + 8 * outer) / 13
    pre, post = center[:, :20], center[:, 20:]
    first = post[:, :3].mean(1, keepdims=True)
    amp = _norm(first[:, 0])
    # Mínimos cuadrados en la métrica de ruido del reposo. El suelo limita
    # la amplificación de un canal prácticamente constante o cuantizado.
    cov = pre.swapaxes(1, 2) @ pre / 20
    reg = 0.0001 + np.trace(cov, axis1=1, axis2=2) * 0.05
    inv = np.linalg.solve(cov + reg[:, None, None] * np.eye(3), first.swapaxes(1, 2))
    info = first @ inv
    weighted = ((post @ inv) / np.maximum(info, 1e-4))[:, :, 0]
    core = inner[:, 20:]
    edge = outer[:, 20:]
    center0 = core[:, :3].mean(1, keepdims=True)
    edge0 = edge[:, :3].mean(1, keepdims=True)
    axis = _project(post, first)
    curves = np.stack(
        (
            weighted,
            axis,
            _project(post[:, :, :1], first[:, :, :1]),
            _project(post[:, :, :2], first[:, :, :2]),
            _project(core, center0),
            _project(edge, edge0),
        ),
        axis=2,
    )
    strength = np.column_stack(
        (
            amp,
            amp,
            abs(first[:, 0, 0]),
            _norm(first[:, 0, :2]),
            _norm(center0[:, 0]),
            _norm(edge0[:, 0]),
        )
    )
    smooth = _smooth(curves.clip(-3, 3))
    tail = smooth[:, 90:]
    ending = tail.mean(1)
    values = [
        _cross(smooth, strength),
        smooth[:, 79:82].mean(1),
        ending,
        (tail.mean(1) - smooth[:, 70:81].mean(1)) / 2,
        tail.std(1),
        np.maximum(smooth[:, 5:] - smooth[:, :-5], 0).max(1),
    ]
    # Cambio de dirección que una recuperación escalar no puede explicar.
    orth = _smooth(post - first * axis[:, :, None])
    change = _norm(orth[:, 5:] - orth[:, :-5])
    spread = np.sqrt(np.mean(pre**2, axis=(1, 2)))
    start = orth[:, 4:20].mean(1)
    end = orth[:, 86:].mean(1)
    late = post[:, 90:].mean(1)
    qq = q[:, :, :13].mean(2) - q[:, :, 13:].mean(2)
    texture = qq[:, 20:] - qq[:, :20].mean(1, keepdims=True)
    seen = np.isfinite(pos).all(-1)
    angle = np.where(seen[:, :, None], pos, 0.0).astype(float).clip(-64, 64)
    moved = seen[:, 25:] & seen[:, 20:-5]
    speed = _norm(angle[:, 25:] - angle[:, 20:-5]) * moved
    extras = np.column_stack(
        (
            amp,
            np.sqrt(info[:, 0, 0].clip(min=0)),
            spread,
            _norm(pair[:, 20:] - bg[:, 20:, None]).mean((1, 2)),
            _norm(bg[:, 90:].mean(1) - bg[:, 20:23].mean(1)),
            _norm(start),
            _norm(end),
            _norm(end) / (0.01 + spread),
            _norm(end - start),
            change.max(1),
            change.mean(1),
            late,
            ending[:, 4] - ending[:, 5],
            abs(smooth[:, 60:, 4] - smooth[:, 60:, 5]).mean(1),
            texture[:, 90:].mean(1),
            _corr(_norm(orth), abs(texture)),
            _corr(change * moved, speed),
            np.sqrt(np.mean(speed**2, axis=1)),
            moved.mean(1),
            ok,
        )
    )
    x = np.column_stack((np.stack(values, axis=2).reshape(len(z), -1), extras))
    return np.where(ok[:, None], x, 0.0)


def extract(z, q, pos):
    """(B,121,21,3), (B,121,21), (B,121,2) → (B, WIDTH). Sin estado de lote."""
    z, q, pos = map(np.asarray, (z, q, pos))
    if (
        z.ndim != 4
        or z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:-1]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError("Se requieren 20 instantes de reposo y 101 desde la retirada")
    out = np.empty((len(z), WIDTH), dtype=float)
    for i in range(0, len(z), 128):
        sl = slice(i, i + 128)
        out[sl] = _block(z[sl], q[sl], pos[sl])
    return out
