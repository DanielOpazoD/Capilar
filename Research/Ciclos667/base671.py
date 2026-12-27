"""Referencia 663C por lotes de observaciones independientes de Directa 570.

Usar un hilo de Torch por proceso en evaluaciones paralelas. Las matrices
contienen 20 observaciones de reposo y 101 desde la retirada, a 10 Hz.
"""

from importlib import import_module

import color660
import decision663
import inferir631
import inferir638
import inferir645
import inferir654
import inferir661
import lector627
import numpy as np
import perfil656
import torch
from decision605 import rules
from decision607 import score607
from extraer602 import capture, original
from huella647 import spatial
from trayectoria603 import trace


def _entry(z, q, pos):
    """Aplicar los dos controles de lector607 antes de las redes posteriores."""
    # Los dos módulos históricos fijan el número global de hilos al
    # importarse. Mantener la configuración del programa que llama.
    threads = torch.get_num_threads()
    try:
        import_module("inferir597")
        from experto604 import features
        from experto604 import predict as expert
        from pares607 import predict as compare
        from red604 import predict as neural
    finally:
        if torch.get_num_threads() != threads:
            torch.set_num_threads(threads)
    # Igual que evidence607, calcular los resúmenes en doble precisión
    # después de redondear a float32 en la entrada.
    rows = np.stack(
        [
            capture(a.astype(float), b.astype(float), c.astype(float))
            for a, b, c in zip(z, q, pos, strict=True)
        ]
    )
    ref = original(rows[:, :, :32])
    idx = np.flatnonzero(ref["valid"])
    if not idx.size:
        return idx, None
    rows = rows[idx]
    curves = np.stack([trace(z[i]) for i in idx])
    ref = {k: v[idx] for k, v in ref.items()}
    tree = expert(features(rows, curves, ref))
    votes = np.zeros((len(idx), 4, 3, 9), dtype="f")
    for i in np.flatnonzero(rules()["general"]["mix"]):
        votes[:, i] = neural(rows, curves, ref["f"], i)
    first = score607(ref, votes, tree, compare(rows, curves, ref["f"]))
    ok = first[2]
    return idx[ok], tuple(v[ok] for v in first)


def _block(z, q, pos):
    result = np.full(len(z), np.nan)
    finite = np.isfinite(z).all((1, 2, 3)) & np.isfinite(q).all((1, 2))
    ids = np.flatnonzero(finite)
    if not ids.size:
        return result
    selected, evidence = _entry(z[ids], q[ids], pos[ids])
    if not selected.size:
        return result
    ids = ids[selected]
    args = z[ids], q[ids], pos[ids]
    old, curves = lector627.restore(*args)
    previous = lector627.spatial(*args, camera=True)
    a = lector627.reference(*evidence, old, previous)
    f, _ = lector627.network(*args, ablation=True)
    g, _ = inferir631.predict(*args)
    h, _ = inferir638.predict(*args)
    k, _ = inferir645.predict(*args)
    u, _, new = inferir654.predict(*args)
    _, _, color = color660.combine(curves["red"], new, *args)
    v, _ = inferir661.predict(*args)
    scores = decision663.candidates(
        a, f, g, h, k, spatial(args[0]), u, perfil656.extract(*args), v, color
    )
    result[ids] = scores["663C"]
    if np.any((result <= 0) | (result > 8)):
        raise ValueError("Cruce fuera de la ventana de medida")
    return result


@torch.no_grad()
def read_batch(z, q, pos):
    """Devuelve un T90 en segundos por fila o NaN si se abstuvo el lector."""
    z, q, pos = (np.asarray(x, dtype="f") for x in (z, q, pos))
    if (
        z.ndim != 4
        or z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:3]
        or pos.shape != (len(z), 121, 2)
    ):
        raise ValueError(
            "Se esperaban lotes compatibles de color, textura y movimiento"
        )
    out = np.empty(len(z))
    for i in range(0, len(z), 64):
        s = slice(i, i + 64)
        out[s] = _block(z[s], q[s], pos[s])
    return out
