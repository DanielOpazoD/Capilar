"""594B. Análisis secundario de soporte incompleto, posterior a la auditoría de captura.

La máscara sale solo de referencias de cámara obtenidas durante el primer segundo.
Las zonas descartadas conservan NaN en los 121 instantes. No se imputan canales
ni se desplazan coordenadas. Se usa la lectura 594 intacta en perfiles completos.
"""

import json
from collections import Counter
from pathlib import Path

import numpy as np
from directa573 import colors
from nativo580 import ERRORS, _clip, _grid8, _gyro, nearest
from observacion576 import C
from serie564 import require

from nativo594 import ROOT
from nativo594 import read as strict_read
from nativo594 import samples as strict_samples


def support(doc):
    """Centro y al menos dos parches en ambos sentidos de cada eje."""
    central = doc["references"]
    ring = doc["ringReferences"]
    require(len(central) == 13 and len(ring) == 8, "Geometría incorrecta")
    keep = np.array([x["state"] == "ready" for x in central + ring])
    require(keep[13:].all(), "Falta un testigo periférico")
    active = keep[:13]
    require(active[6] and active.sum() >= 10, "Centro o superficie insuficiente")
    coords = C[active]
    for sign in (1, -1):
        require(((coords * sign > 0).sum(0) >= 2).all(), "Superficie unilateral")
    return keep


def _window(doc, release, sec, keep):
    deadline = release + sec * 1_000_000
    part = _clip(doc, deadline)
    t, gap, z = colors(part)
    aux = part["auxiliary570"]
    rows = aux["samples"]
    require(len(rows) == len(t), "Falta una lectura auxiliar")
    require(
        release in t and not gap.any() and t[-1] >= deadline - 23_000,
        "Retirada o ventana incompleta",
    )
    require(
        not any(
            f["issues"]
            for f in part["frames"]
            if f["cameraUS"] < 2_000_000 or f["cameraUS"] >= release
        ),
        "Se perdió el seguimiento o el bloqueo",
    )
    cfg = np.asarray([s.get("settings") for s in rows], float)
    require(
        cfg.shape == (len(t), 6)
        and np.isfinite(cfg).all()
        and np.all(abs(cfg[:, :5]) <= 0.03)
        and np.all(abs(cfg[:, 5]) <= 0.01),
        "Configuración inestable",
    )
    torch = np.asarray([s.get("torch") for s in rows], float)
    require(
        torch.shape == t.shape
        and np.isfinite(torch).all()
        and np.ptp(torch) < 0.01
        and torch.min() >= 0
        and torch.max() <= 1,
        "Cambió la fuente continua",
    )
    ratio = aux.get("ambientRatio")
    require((ratio is not None) == (torch[0] > 0), "Falta comparación de luz")
    if ratio is not None:
        r = np.asarray(ratio, float)
        require(
            r.shape == (21,) and np.isfinite(r).all() and ((r > 0) & (r < 1)).all(),
            "Comparación de luz incompleta",
        )
    q = np.asarray([s["texture"] for s in rows], float)
    require(q.shape == (len(t), 21), "Geometría de textura")
    # El conjunto de zonas es fijo. Un fallo posterior en una zona aceptada
    # no la convierte en prescindible. Exigir continuidad incluso entre muestras.
    visible = (t < 2_000_000) | (t >= release)
    require(
        np.isfinite(q[visible][:, keep]).all()
        and np.isfinite(z[visible][:, keep]).all(),
        "Pérdida posterior de una zona con referencia",
    )
    require(
        np.isnan(z[:, ~keep]).all() and np.isnan(q[:, ~keep]).all(),
        "Señal presente sin referencia",
    )
    pose, _ = _gyro(t, rows, deadline)
    ids = (
        _grid8(t, release)
        if sec == 8
        else nearest(t, release + np.arange(81, 101) * 100_000)
    )
    return z[ids], q[ids], pose[ids]


def read(doc, release_us):
    """Lee una toma sin etiquetas. En errores, conserva el prefijo que ya era válido."""
    z = np.full((121, 21, 3), np.nan)
    q = np.full((121, 21), np.nan)
    pos = np.full((121, 2), np.nan)
    try:
        require(
            type(release_us) is int and 2_000_000 <= release_us < 40_000_000,
            "Falta el inicio externo",
        )
        keep = support(doc)
        if keep.all():
            return strict_read(doc, release_us)
        z[:101], q[:101], pos[:101] = _window(doc, release_us, 8, keep)
    except ERRORS as exc:
        return z, q, pos, str(exc) or "Registro inválido"
    try:
        a, b, c = _window(doc, release_us, 10, keep)
        require(
            np.isfinite(c).all() == np.isfinite(pos[:101]).all(),
            "Cambió la disponibilidad del giro en la cola",
        )
        z[101:], q[101:], pos[101:] = a, b, c
    except ERRORS as exc:
        return z, q, pos, "Cola auxiliar: " + str(exc)
    return z, q, pos, None


def samples(root=ROOT):
    """Mantiene las filas 594 completas. Solo reabre señales con ausencia de color."""
    root = Path(root)
    for key, group, kind, d, z, q, pos in strict_samples(root):
        if not np.isfinite(z).all() or not np.isfinite(q).all():
            doc = json.loads((root / "camara594" / key).read_bytes())
            # El protocolo Swift fija en todos los ensayos la misma retirada externa.
            z, q, pos, _ = read(doc, 4_000_000)
        yield key, group, kind, d, z, q, pos


if __name__ == "__main__":
    print("Número de zonas centrales válidas por toma")
    print(
        Counter(
            int(np.isfinite(z[:, :13]).all((0, 2)).sum()) for *_, z, q, pos in samples()
        )
    )
