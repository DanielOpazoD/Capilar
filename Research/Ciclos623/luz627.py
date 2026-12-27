"""Contrafactual cromático aislado, posterior a la captura de transferencia602.

Dos observaciones por toma. Se conservan escena, tejido, ruido, pose, textura,
verde y procesado. Tras la retirada se aplican ganancias R/B constantes dentro
de cada parche. La temperatura de un radiador ideal en tres bandas estrechas es
solo un parámetro para generar derivas de color opuestas. No simula un sensor
real ni recalcula exposición, reflejos, saturación o balance de blancos.

Las dos versiones se deben inferir por separado, sin etiquetas ni acceso al par.
El objetivo es el CAMBIO de las componentes centrales, no su nivel absoluto.
Atribuir toda variación al entorno es exacto por construcción en este ensayo.
El éxito aislado no demuestra identificación de la causa en vídeo real.
"""

from pathlib import Path

import numpy as np
import transferencia602
from dominio596 import XY

WORK = Path(__file__).resolve().parents[2] / "build/ciclos623"
START, FAMILIES = 8260000, 128
CAMERAS = ("normal", "perturbada")
COMPONENTS = ("tejido", "entorno", "procesador")
T0 = 4700.0


def _step(u):
    v = np.clip(u, 0, 1)
    return v**2 * (3 - 2 * v)


def field(seed):
    """Ganancias logarítmicas y diseño por familia. Sin acceso a curvas o imágenes."""
    index = int(seed) - START
    if not 0 <= index < FAMILIES:
        raise ValueError("Semilla ajena al diseño")
    # Cada octava semilla pertenece al mismo estrato de duración de 602.
    # Sortear dos veces el factorial 2×2×2 en cada estrato sin leer el T90.
    assignment = np.random.default_rng([627, 826, index % 8]).permutation(16)
    code = int(assignment[index // 8] % 8)
    rng = np.random.default_rng([627, 826, int(seed)])
    u = rng.uniform
    kelvin = (1 if code & 1 else -1) * u(95, 260)
    central, transient = bool(code & 2), bool(code & 4)
    # Todos los parches ven un cambio de igual signo, con distinta intensidad.
    radius2 = ((XY - u(-0.13, 0.13, 2)) ** 2).sum(1)
    peak = np.exp(-radius2 / (2 * u(0.43, 0.66) ** 2))
    spatial = 0.25 + 0.75 * (peak if central else 1 - peak)
    t = np.arange(101) / 10
    pulse = _step((t - u(0.10, 1.25)) / u(1.3, 4.4))
    if transient:
        pulse *= 1 - _step((t - u(5.8, 6.9)) / u(1.4, 2.9))
    temp = T0 + kelvin * pulse[:, None] * spatial

    # Cocientes de radiancia de Planck respecto a 4700 K. El término λ⁻⁵ se
    # cancela. Exponente tonal fijo de 0,60 como aproximación tras la captura.
    c = 1.4388e7 / np.array([620.0, 540.0, 460.0])  # nm·K / nm
    a = np.log(np.expm1(c / T0)) - np.log(np.expm1(c / temp[..., None]))
    gain = 22 * 0.60 * (a[..., [0, 2]] - a[..., 1:2])
    return gain, kelvin, central, transient


def _contrast(z):
    return z[:, 20:, :13, 0].mean(2, dtype=np.float64)


def _family(seed):
    gain, kelvin, central, transient = field(seed)
    rows = transferencia602.family(seed)
    if len(rows) != 8:
        raise ValueError("Familia incompleta")
    z, q, pos = [np.stack([r[j] for r in rows]).astype("f") for j in (3, 4, 5)]
    z1 = z.copy()
    z1[:, 20:, :, :2] += gain
    # Referencia exacta en la escala entregada al lector, incluido el redondeo.
    delta = _contrast(z1) - _contrast(z)
    y = np.zeros((*delta.shape, 3))
    y[:, :, 1] = delta
    target = {
        "id": np.array([f"{seed}.{i}" for i in range(8)]),
        "grupo": np.full(8, seed),
        "deltaKelvinNominal": np.full(8, kelvin),
        "central": np.full(8, central),
        "transitoria": np.full(8, transient),
        "deltaAnillo": (z1[:, 20:, 13:, 0].astype(float) - z[:, 20:, 13:, 0]).mean(2),
        "y": y,
    }
    return {"z": z, "q": q, "pos": pos}, {"z": z1, "q": q, "pos": pos}, target


def generate(work=WORK):
    root = Path(work) / "luzAislada"
    root.mkdir(parents=True, exist_ok=True)
    data = [_family(seed) for seed in range(START, START + FAMILIES)]
    for i, name in enumerate((*CAMERAS, "objetivo")):
        fields = {k: np.concatenate([f[i][k] for f in data]) for k in data[0][i]}
        np.savez(root / f"{name}.npz", **fields)
    return root


def _load(name, work):
    with np.load(Path(work) / "luzAislada" / f"{name}.npz", allow_pickle=False) as f:
        return dict(f)


def observations(camera, work=WORK):
    """Únicas entradas al lector. Nunca se le pasan las dos versiones juntas."""
    if camera not in CAMERAS:
        raise ValueError("Versión desconocida")
    return _load(camera, work)


def labels(work=WORK):
    """Efecto central guardado aparte en orden tejido, entorno y procesador."""
    return _load("objetivo", work)


def _array(x):
    v = np.asarray(x, dtype=np.float64)
    shape = (FAMILIES * 8, 101, 3)
    if v.shape != shape or not np.isfinite(v).all():
        raise ValueError(f"Se esperan predicciones finitas de forma {shape}")
    return v


def _target(work):
    data = labels(work)
    ids = [f"{START + i // 8}.{i % 8}" for i in range(FAMILIES * 8)]
    expected = np.repeat(np.arange(START, START + FAMILIES), 8)
    if not np.array_equal(data["grupo"], expected) or not np.array_equal(
        data["id"], ids
    ):
        raise ValueError("Orden o identidad de las familias incorrectos")
    target = _array(data["y"])
    if (target[:, :, [0, 2]] != 0).any() or (target[:, 0] != 0).any():
        raise ValueError("Objetivo incompatible con la intervención ambiental")
    if not np.any(target[:, :, 1] != 0, axis=1).all():
        raise ValueError(
            "Sin contraste de iluminación no se puede evaluar la atribución"
        )
    return data, target


def _family_stats(change, target):
    """Promediar dentro de cada familia antes de cualquier remuestreo."""
    delta = target[:, :, 1]
    error = change - target
    stats = np.concatenate(
        (
            np.abs(delta[..., None]),
            delta[..., None] ** 2,
            np.abs(error),
            change * delta[..., None],
            np.abs(error.sum(2, keepdims=True)),
        ),
        axis=2,
    )
    return stats.reshape(-1, 8, 101, 9).mean((1, 2))


def _metrics(m, interval=False):
    def value(x):
        if interval:
            return np.quantile(x, [0.025, 0.975]).tolist()
        return float(x)

    def by_source(x):
        return {k: value(x[..., i]) for i, k in enumerate(COMPONENTS)}

    scale = m[..., 0]
    mae = m[..., 2:5]
    return {
        "magnitudObjetivo": value(scale),
        "maeCambio": by_source(mae),
        "maeRelativo": by_source(mae / scale[..., None]),
        "ganancia": by_source(m[..., 5:8] / m[..., 1:2]),
        "maeCierre": value(m[..., 8]),
        "mejoraEntornoVsSinCambio": value(1 - mae[..., 1] / scale),
        "errorConjuntoVsTodoATejido": value(mae.sum(-1) / (2 * scale)),
    }


def _interval(stats):
    # 2.000 réplicas de familias completas, manteniendo los ocho estratos de
    # duración de 602. La razón se calcula tras promediar cada réplica.
    rng = np.random.default_rng(8260627)
    strata = np.arange(FAMILIES).reshape(-1, 8)
    draws = rng.integers(len(strata), size=(2000, len(strata), 8))
    indices = strata[draws, np.arange(8)]
    return _metrics(stats[indices].mean((1, 2)), interval=True)


def evaluate(normal, perturbada, work=WORK):
    """Recibe dos arrays [1024,101,3] inferidos de forma independiente.

    maeCambio mide el error del cambio frente a [0, deltaCentro, 0]. En tejido
    y procesador equivale a la fuga absoluta. maeRelativo divide cada MAE por
    la media de |deltaCentro|. ganancia es la proyección con signo sobre ese
    cambio, sin intercepto. El vector ideal es [0,1,0]. Una ganancia de 1 no
    garantiza poco error. Una salida inmóvil da fuga 0 pero MAE relativo 1
    en entorno y ganancia 0. Por eso se informan los tres resultados.

    errorConjuntoVsTodoATejido compara la suma de los tres MAE con el error
    de atribuir todo al tejido. En este contrafactual, la regla «todo al
    entorno» obtiene error cero por definición. No se divide por ese cero.
    """
    data, target = _target(work)
    change = _array(perturbada) - _array(normal)
    stats = _family_stats(change, target)
    tissue = np.zeros_like(target)
    tissue[:, :, 0] = target[:, :, 1]
    transient = data["transitoria"][::8]
    core = data["central"][::8]
    warm = data["deltaKelvinNominal"][::8] < 0
    groups = {
        "calida": warm,
        "fria": ~warm,
        "mayorEnCentro": core,
        "mayorEnAnillo": ~core,
        "transitoria": transient,
        "persistente": ~transient,
    }
    return {
        "familias": FAMILIES,
        "pares": len(target),
        "unidades": "22·Δlog(R/G)",
        "modelo": _metrics(stats.mean(0)),
        "ic95Pareado": _interval(stats),
        "todoATejido": _metrics(_family_stats(tissue, target).mean(0)),
        "todoAEntorno": _metrics(_family_stats(target, target).mean(0)),
        "sinCambio": _metrics(_family_stats(np.zeros_like(target), target).mean(0)),
        "subgrupos": {
            k: {"familias": int(mask.sum()), **_metrics(stats[mask].mean(0))}
            for k, mask in groups.items()
        },
    }


if __name__ == "__main__":
    print(generate())
