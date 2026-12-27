"""Contraste de verde con respecto al reposo. Tiempo relativo al comienzo de la retirada."""

import numpy as np
from atlas80 import GRID

TIME = 0.50 + 0.25 * np.arange(38)
# 25 centros en coordenadas del material. No son otras 25 observaciones independientes.
U, V = np.meshgrid(np.linspace(-0.90, 0.90, 5), np.linspace(-0.90, 0.90, 5))
CENTERS = np.stack([U.ravel(), V.ravel()], 1)
D2 = ((GRID[:, None] - CENTERS) ** 2).sum(2)
W = np.exp(-D2 / 0.096) * (D2 < 0.25)
W /= W.sum(0)
RAD = np.linalg.norm(CENTERS, axis=1)
INNER = RAD < 0.69
OUTER = RAD > 1
# Centro y cuatro desplazamientos. Los cuatro últimos desplazan la zona 0,45 radios de retícula.
MASK = np.stack(
    [
        np.roll(INNER.reshape(5, 5), delta, axis).reshape(-1)
        for delta, axis in ((0, 0), (1, 0), (-1, 0), (1, 1), (-1, 1))
    ]
).astype(float)
MASK /= MASK.sum(1, keepdims=True)


def material(raw):
    """Usar desplazamientos desde el reposo. Se excluyen verdes recortados, aunque el rojo sea utilizable."""
    a = np.asarray(raw, dtype=np.float32)
    if a.shape[1:] != (39, 150, 4) or not np.isfinite(a).all():
        raise ValueError("Registro de tejido incompleto")
    g = a[..., 1]
    ok = (g > 1) & (g < 254)
    logg = np.log(g.clip(1))
    diff = logg[:, 1:] - logg[:, :1]
    keep = ok[:, 1:] & ok[:, :1]
    # Menos confianza en parches difíciles de registrar. La falta de todos los puntos queda marcada.
    w = keep * (0.20 + 0.8 * a[:, 1:, :, 3].clip(0, 1))
    gw = w * diff
    q = w[:, :, :127] @ W
    z = (gw[:, :, :127] @ W) / q.clip(1e-6)
    refs = []
    confidence = []
    for sl in (slice(127, 135), slice(135, 140), slice(140, 145), slice(145, 150)):
        refs.append(gw[:, :, sl].sum(2) / w[:, :, sl].sum(2).clip(1e-6))
        confidence.append(w[:, :, sl].mean(2))
    refs = np.stack(refs, -1)
    refq = np.stack(confidence, -1)
    return z, q, refs, refq


def crossing(v, ratio):
    """Primer retorno sostenido al umbral en dos ventanas. Se informa ausencia si no aparece."""
    initial = v[:, :2].mean(1)
    target = ratio * initial
    good = v <= target[:, None]
    pair = good[:, 1:] & good[:, :-1]
    j = pair.argmax(1)
    n = np.arange(len(v))[:, None]
    k = np.arange(v.shape[2])
    y = v[n, j, k]
    prev = v[n, (j - 1).clip(0), k]
    frac = np.where(j == 0, 0, ((target - y) / (prev - y).clip(1e-6)).clip(0, 1))
    usable = pair.any(1) & (initial > 0.008)
    return np.where(usable, TIME[j] - 0.25 * frac, 10.0), usable


def optical(raw, when, show=False):
    z, q, refs, refq = material(raw)
    # Testigo común al mapa para una vista. Se comparan todos los testigos por separado.
    # Un parche sin señal no equivale a un retorno al color de reposo.
    support = (q > 1.0e-5).astype(float) @ MASK.T
    cent = (z @ MASK.T) / support.clip(1.0e-5)
    available = (support[:, :, 0].min(1) > 0.55) & (refq.min((1, 2)) > 0.0)
    registered = np.mean(raw[:, 1:, :127, 3], axis=(1, 2)) > 0.015
    available &= registered
    ref = np.concatenate([np.zeros_like(refs[:, :, :1]), refs], 2)
    raw_views = (cent[:, :, :, None] - ref[:, :, None, :]).reshape(len(z), 38, 25)
    # Filtro simétrico. El lector es retrospectivo.
    x = np.pad(raw_views, ((0, 0), (1, 1), (0, 0)), mode="edge")
    views = (x[:, :-2] + 2 * x[:, 1:-1] + x[:, 2:]) * 0.25
    # El objetivo de 0,10 usa el reposo anterior. Un cambio del ±5% en el recorrido completo
    # desplaza el umbral residual en ∓0,045 de la amplitud inicial. Es una prueba de sensibilidad.
    t, ok = crossing(views, 0.1)
    lo, _ = crossing(views, 0.145)
    hi, _ = crossing(views, 0.055)
    central = views[:, :, :5]
    start = central[:, :2].mean(1)
    end = central[:, -4:].mean(1)
    delta = start - end
    # Comparador vulnerable por diseño. Útil para medir la dependencia del extremo.
    late = central - end[:, None]
    tailt, tailok = crossing(late, 0.1)
    quality = (q[:, :, INNER].mean((1, 2)) > 0.03) & (refq.mean((1, 2)) > 0.025)
    quality &= available
    count = ok[:, :5].sum(1)
    median = np.sort(t[:, :5])[np.arange(len(t)), ((count - 1) // 2).clip(0)]
    # Nunca producir una fecha sin evidencia de al menos dos testigos además del directo.
    green_ok = quality & (count >= 3) & (ok[:, 1:5].sum(1) >= 2)
    median = np.where(green_ok, median, 10.0)
    if show:
        return dict(
            zones=z,
            quality=q,
            refs=refs,
            ref_quality=refq,
            views=views,
            t=t,
            low=lo,
            high=hi,
            valid=green_ok,
            time=median,
            tail=tailt,
        )
    vals = []

    def describe(y):
        vals.extend([y.mean(1), y.std(1), y.min(1), y.max(1)])

    signal = z[:, :, INNER].mean(2) - z[:, :, OUTER].mean(2)
    residual = z - cent[:, :, :1]
    # Efectos de orientación en coordenadas del dedo. Las escalas son relativas.
    axes = residual @ CENTERS / np.sum(CENTERS**2, axis=0)
    tilt = np.linalg.norm(axes, axis=2)
    bend = np.linalg.norm(np.diff(axes, axis=1), axis=2)
    for y in (q[:, :, INNER].mean(2), refq.mean(2), tilt, bend, refs.std(2), signal):
        describe(y)
    vals.extend(
        [
            count / 5.0,
            ok.mean(1),
            tailok.mean(1),
            green_ok,
            median - when,
            (abs(t - when[:, None]) < 0.5).mean(1),
            (hi - lo).mean(1),
            ((hi - lo) > 0.5).mean(1),
            (abs(t[:, :5] - tailt) > 0.5).mean(1),
        ]
    )
    for y in (
        start,
        end,
        delta,
        end / start.clip(0.025),
        central[:, -4:].std(1),
        t[:, :5] - when[:, None],
        tailt - when[:, None],
        (hi - lo)[:, :5],
    ):
        vals.extend(y.T)
        describe(y)
    for off in (-0.50, 0, 0.50, 1.0):
        a = np.maximum(
            0, 1 - abs(TIME[None, :] - (when[:, None] + off).clip(0.5, 9.75)) / 0.25
        )
        k = lambda y: np.einsum("nt,nt...->n...", a, y)
        y = k(central)
        vals.extend(y.T)
        describe(y / start.clip(0.025))
        vals.extend([k(signal), k(tilt), k(refs.std(2)), k(residual.std(2))])
    vals.extend(
        [
            signal[:, :3].mean(1),
            signal[:, -4:].mean(1),
            signal[:, -8:-4].mean(1),
            (abs(signal[:, -4:]) < 0.01).mean(1),
            q.min((1, 2)),
            refq.min((1, 2)),
        ]
    )
    from robustez241 import margins

    m = margins(views, when)
    f = np.column_stack([*vals, m])
    assert np.isfinite(f).all()
    return dict(
        features=f,
        margin=m,
        green=median,
        ok=green_ok,
        spread=(hi - lo).mean(1),
        agreement=(abs(t - when[:, None]) < 0.50).mean(1),
        tail=tailt[:, 2],
        tailok=tailok[:, 2] & quality,
        available=available,
    )


def profile(raw, when):
    batches = [
        optical(raw[i : i + 64], when[i : i + 64]) for i in range(0, len(raw), 64)
    ]
    return {k: np.concatenate([b[k] for b in batches]) for k in batches[0]}


if __name__ == "__main__":
    from rutas240 import T, LAST

    data = np.load(LAST / "desarrollo.npz")
    z = profile(np.load(T / "reticula/dev.npy", mmap_mode="r"), data["base"])
    np.savez(T / "verde.npz", **z)
    print(z["features"].shape, z["ok"].sum())
