"""Prueba de sensibilidad al ajuste local de color con memoria temporal.

Cada semilla parte de transferencia602.family(seed). Tras la retirada, se
simula una corrección de brillo y cromaticidad que trata de estabilizar la
escena. Mientras persista un cambio de color, el procesador va incorporando
una fracción de ese cambio a su referencia local. Esto puede ocultar una
recuperación incompleta o alterar la fecha aparente de un cruce.

La intervención actúa sobre medias de parches después del muestreo. Supone
ganancia RGB positiva y uniforme dentro de cada parche, sin recorte adicional.
El coeficiente de variación del verde es invariante a esa ganancia. Se mantiene
la textura q y el giro medido. El estado se reinicia en la retirada porque la
oclusión no se observa. Es una aproximación de estrés, sin calibración física
ni pretensión de reproducir el procesador de un fabricante.

Usar solo para evaluación. Para aislar el efecto comparar las mismas semillas
con la cámara 602 original, emparejadas por familia, sin duplicar el denominador.
"""

import numpy as np
import transferencia602
from dominio596 import XY


def _parameters(seed):
    """Mismo procesador para todas las tomas. Sin consultar su clase ni T90."""
    rng = np.random.default_rng([618, 41, int(seed)])
    radius = rng.uniform(0.24, 0.60)
    distance2 = np.sum((XY[:, None] - XY[None, :]) ** 2, axis=2)
    spatial = np.exp(-distance2 / (2 * radius**2))
    spatial /= spatial.sum(axis=1, keepdims=True)
    # Constante temporal en segundos a 10 Hz. Ganancias expresadas como
    # fracción del cambio logarítmico local que se intenta compensar.
    tau = rng.uniform(0.55, 2.2)
    chroma, green = rng.uniform(0.06, 0.30), rng.uniform(0.06, 0.22)
    strength = np.array([chroma, chroma, green])
    return spatial, -np.expm1(-0.1 / tau), strength


def adapt(z, seed):
    """Transformación causal independiente por señal, con z de forma (...,121,21,3)."""
    z = np.asarray(z, dtype=float)
    if z.shape[-3:] != (121, 21, 3) or not np.isfinite(z).all():
        raise ValueError("Se esperan 121 instantes y 21 zonas de tres componentes")
    spatial, alpha, strength = _parameters(seed)
    out = z.copy()
    smooth = spatial @ z[..., 20:, :, :]
    state = np.zeros_like(smooth[..., 0, :, :])
    # Las componentes son 22 veces los cambios de log R/G, B/G y G.
    # Limitar el corrector por componente mantiene acotadas las ganancias.
    # Aplicar primero la corrección y solo después integrar el cuadro actual.
    for t in range(101):
        out[..., t + 20, :, :] -= np.clip(state * strength, -0.55, 0.55)
        state += alpha * (smooth[..., t, :, :] - state)
    return out


def family(seed):
    """Ocho tuplas sin campo extra. Solo z difiere de la serie original."""
    rows = transferencia602.family(seed)
    transformed = adapt(np.stack([row[3] for row in rows]), seed)
    return [
        (name, d, path, z, q, pos)
        for (name, d, path, _, q, pos), z in zip(rows, transformed, strict=True)
    ]


def _observations(seed):
    scenes = family(seed)
    rows = []
    for i, (name, truth, curve, *_) in enumerate(scenes):
        if (truth > 0) != (name == "llega") or (truth > 0) != (curve[80] >= 0.90):
            raise ValueError("Referencia temporal inválida")
        rows.append(
            {
                "id": f"{seed}.{i}",
                "grupo": seed,
                "caso": name,
                "verdad": float(truth) if truth else None,
                "tardio": float(np.interp(0.90, curve, np.arange(101) / 10))
                if name == "pendiente" and curve[-1] >= 0.90
                else None,
            }
        )
    return rows, {
        key: np.stack([r[j] for r in scenes]).astype("f")
        for j, key in enumerate(("z", "q", "pos"), 3)
    }


def generate(work, workers=2):
    import json
    from concurrent.futures import ProcessPoolExecutor
    from pathlib import Path

    from banco618 import BANKS

    start, count, kind = BANKS["luz618"]
    if kind != "otrasLuces":
        raise ValueError("La serie de referencia debe usar la cámara 602")
    root = Path(work)
    folder = root / "tono618"
    folder.mkdir(parents=True, exist_ok=True)
    label = root / "tono618.json"
    if not label.is_file():
        rows = []
        with ProcessPoolExecutor(workers) as pool:
            for j in range(0, count, 128):
                seeds = range(start + j, start + min(j + 128, count))
                data = list(pool.map(_observations, seeds, chunksize=4))
                rows.extend(r for labels, _ in data for r in labels)
                np.savez(
                    folder / f"raw{j:05}.npz",
                    **{
                        k: np.concatenate([obs[k] for _, obs in data])
                        for k in ("z", "q", "pos")
                    },
                )
        label.write_text(json.dumps(rows, allow_nan=False))
    rows = json.loads(label.read_bytes())
    if len(rows) != 8 * count or any(
        r["id"] != f"{start + i // 8}.{i % 8}" or r["grupo"] != start + i // 8
        for i, r in enumerate(rows)
    ):
        raise ValueError("Serie fuera de orden o sin correspondencia con luz618")
    return rows


def main():
    from banco618 import WORK, baseline

    rows = generate(WORK)
    print("tono618 simulaciones", len(rows), flush=True)
    baseline("tono618", rows, work=WORK, workers=2)


if __name__ == "__main__":
    main()
