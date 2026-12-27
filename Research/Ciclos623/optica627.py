"""Examen contrafactual de las tres componentes del contraste en 13 zonas.

La señal es 22·Δlog(R/G) con su signo original, de 0 a 10 s tras la retirada.
El tejido se define por el simulador bajo luz fija. El entorno recoge todo
el residual de la captura ordinaria, incluidos luz, movimiento, reflejos,
textura, respuesta tonal y ruido. El procesador es el cambio adicional por
la intervención de cámara. Es una descomposición operacional en esta escala,
sin suponer aditividad de las radiancias ni identificar causas en un iPhone.

Las dos cámaras comparten las mismas familias de examen. Inferir cada una
por separado, sin dar acceso al par, al identificador ni a sus etiquetas.
"""

from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build/ciclos623"
START = 8250000
FAMILIES = 128
CAMERAS = ("normal", "adaptada")
COMPONENTS = ("tejido", "entorno", "procesador")


def contrast(z):
    """Contraste promedio de las 13 zonas centrales en los 101 instantes."""
    z = np.asarray(z)
    if z.ndim != 4 or z.shape[1:] != (121, 21, 3):
        raise ValueError("Se esperaba z de forma [n,121,21,3]")
    return z[:, 20:, :13, 0].mean(2, dtype=np.float64)


def _family(seed):
    from adversario618 import adapt
    from objetivo608 import family

    rows, clean = family("602", seed)
    if len(rows) != 8:
        raise ValueError("Familia incompleta")
    z, q, pos = [np.stack([r[j] for r in rows]) for j in (3, 4, 5)]
    z0 = z.astype("f")
    z1 = adapt(z, seed).astype("f")
    shared = {"q": q.astype("f"), "pos": pos.astype("f")}
    labels = {
        "id": np.array([f"{seed}.{i}" for i in range(len(rows))]),
        "grupo": np.full(len(rows), seed),
        "caso": np.array([r[0] for r in rows]),
        "T90": np.array([r[1] or np.nan for r in rows]),
        "curva": np.stack([r[2] for r in rows]),
    }
    tissue = clean[:, :, :, 0].mean(2)
    original = contrast(z0)
    environment = original - tissue
    obs = (dict(z=z0, **shared), dict(z=z1, **shared))
    targets = []
    for scene in obs:
        processor = contrast(scene["z"]) - original
        y = np.stack((tissue, environment, processor), axis=2)
        targets.append(dict(y=y, **labels))
    return obs, targets


def generate(work=WORK):
    """Escribe las observaciones en orden semilla/escena y etiquetas aparte."""
    root = Path(work) / "optica627"
    root.mkdir(parents=True, exist_ok=True)
    families = [_family(seed) for seed in range(START, START + FAMILIES)]
    for i, camera in enumerate(CAMERAS):
        for j, suffix in enumerate(("", "_labels")):
            fields = families[0][j][i]
            arrays = {k: np.concatenate([f[j][i][k] for f in families]) for k in fields}
            np.savez(root / (camera + suffix + ".npz"), **arrays)
    return root


def _load(camera, suffix, work):
    if camera not in CAMERAS:
        raise ValueError("Cámara desconocida")
    path = Path(work) / "optica627" / (camera + suffix + ".npz")
    with np.load(path, allow_pickle=False) as f:
        return dict(f)


def observations(camera, work=WORK):
    """Solo observaciones z, q y pos para enviar al lector."""
    return _load(camera, "", work)


def labels(camera, work=WORK):
    """Solo para auditar o puntuar después de la inferencia."""
    return _load(camera, "_labels", work)


def trivial(z):
    """Atribuye todo el contraste observado al tejido."""
    m = contrast(z)
    out = np.zeros((*m.shape, 3))
    out[:, :, 0] = m
    return out


def _pred(v, n):
    v = np.asarray(v, dtype=float)
    if v.shape != (n, 101, 3) or not np.isfinite(v).all():
        raise ValueError(f"Se esperan {n} predicciones finitas de forma [101,3]")
    return v


def _pair(normal, adaptada, work):
    n = FAMILIES * 8
    pred = tuple(_pred(p, n) for p in (normal, adaptada))
    a, b = (labels(camera, work) for camera in CAMERAS)
    ids = [f"{START + i // 8}.{i % 8}" for i in range(n)]
    if not np.array_equal(a["id"], ids):
        raise ValueError("Familias ópticas en orden incorrecto")
    for k in ("id", "grupo", "caso", "T90", "curva"):
        np.testing.assert_array_equal(a[k], b[k])
    truth = (_pred(a["y"], n), _pred(b["y"], n))
    np.testing.assert_array_equal(truth[0][:, :, :2], truth[1][:, :, :2])
    if truth[0][:, :, 2].any() or truth[1][:, 0, 2].any():
        raise ValueError("Efecto de cámara antes de acumular señal")
    baseline = tuple(trivial(observations(c, work)["z"]) for c in CAMERAS)
    for t, base in zip(truth, baseline, strict=True):
        np.testing.assert_allclose(t.sum(2), base[:, :, 0], atol=1e-10, rtol=0)
    return a, truth, baseline, pred


def _components(v):
    return dict(zip(COMPONENTS, map(float, v), strict=True))


def _abs_mean(v):
    return _components(np.abs(v).mean((0, 1)))


def metrics(prediction, target):
    """Error por componente y error de cierre. Cada secuencia tiene igual peso."""
    target = _pred(target, len(target))
    pred = _pred(prediction, len(target))
    if not len(pred):
        raise ValueError("Faltan observaciones")
    error = pred - target
    return {
        "mae": _abs_mean(error),
        "sesgo": _components(error.mean((0, 1))),
        "p95MaePorToma": _components(np.quantile(np.abs(error).mean(1), 0.95, axis=0)),
        "maeCierre": float(np.abs(error.sum(2)).mean()),
    }


def _paired_stats(pred, truth):
    """Cambios adaptada − normal, sin tratar las copias como nuevas tomas."""
    before, after = [metrics(p, t) for p, t in zip(pred, truth, strict=True)]
    change = pred[1] - pred[0]
    target_change = truth[1] - truth[0]
    return {
        "normal": before,
        "adaptada": after,
        "cambio": {
            "deltaMae": {k: after["mae"][k] - before["mae"][k] for k in COMPONENTS},
            "magnitudMedia": _abs_mean(change),
            "magnitudObjetivo": _abs_mean(target_change),
            "maeCambio": _abs_mean(change - target_change),
        },
    }


def _intervals(pred, truth, baseline):
    """Remuestreo pareado de 128 familias completas, nunca de puntos o cámaras."""
    rng = np.random.default_rng(627)
    n = FAMILIES
    draws = rng.integers(n, size=(2000, n))
    mae = (
        np.abs(np.asarray(pred) - np.asarray(truth)).mean(2).reshape(2, n, 8, 3).mean(2)
    )
    raw = (
        np.abs(np.asarray(baseline) - np.asarray(truth))
        .mean(2)
        .reshape(2, n, 8, 3)
        .mean(2)
    )

    def interval(diff):
        lo, hi = np.quantile(diff[draws].mean(1), [0.025, 0.975], axis=0)
        return {
            k: [float(a), float(b)] for k, a, b in zip(COMPONENTS, lo, hi, strict=True)
        }

    return {
        "deltaMae": interval(mae[1] - mae[0]),
        "normalMenosTrivial": interval(mae[0] - raw[0]),
        "adaptadaMenosTrivial": interval(mae[1] - raw[1]),
    }


def evaluate(normal, adaptada, work=WORK):
    """Dos arrays [n,101,3] en orden tejido, entorno y procesador.

    En «cambio», deltaMae compara el error absoluto medio entre las versiones.
    maeCambio mide cuánto se desvía el cambio estimado del cambio programado.
    Para tejido y entorno ese cambio programado es cero en cada instante.
    """
    meta, truth, base, pred = _pair(normal, adaptada, work)

    def score(mask):
        tt, bb, pp = [tuple(v[mask] for v in pair) for pair in (truth, base, pred)]
        return {
            "familias": int(np.unique(meta["grupo"][mask]).size),
            "pares": int(mask.sum()),
            "modelo": _paired_stats(pp, tt),
            "trivial": _paired_stats(bb, tt),
        }

    masks = {str(k): meta["caso"] == k for k in np.unique(meta["caso"])}
    masks["6a8"] = meta["T90"] >= 6
    masks["7.5a8"] = meta["T90"] >= 7.5
    total = score(np.ones(len(meta["id"]), dtype=bool))
    return {
        **total,
        "unidades": "22·Δlog(R/G)",
        "ic95Pareado": _intervals(pred, truth, base),
        "subgrupos": {k: score(mask) for k, mask in masks.items() if mask.any()},
    }


def examples(indices, normal, adaptada, work=WORK):
    """Trayectorias ilustrativas para el visor, identificadas por índice o id."""
    meta, truth, base, pred = _pair(normal, adaptada, work)
    lookup = {key: i for i, key in enumerate(meta["id"])}
    out = []
    for idx in indices:
        i = lookup[idx] if isinstance(idx, str) else int(idx)
        if not 0 <= i < len(lookup):
            raise IndexError(i)
        t = meta["T90"][i]
        scene = {
            "id": str(meta["id"][i]),
            "caso": str(meta["caso"][i]),
            "T90": float(t) if np.isfinite(t) else None,
            "curva": meta["curva"][i].tolist(),
        }
        for j, camera in enumerate(CAMERAS):
            scene[camera] = {
                "observado": base[j][i, :, 0].tolist(),
                "objetivo": truth[j][i].tolist(),
                "modelo": pred[j][i].tolist(),
            }
        out.append(scene)
    return out


if __name__ == "__main__":
    print(generate())
