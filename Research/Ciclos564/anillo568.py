"""Experimento de luz acompañante. Solo para Directa 564 con testigos y origen externo."""

import argparse
import json
from pathlib import Path

import numpy as np

from serie564 import require, sensor

# Orden de los puntos de DirectCapture y de los testigos en el teléfono.
inner = np.array(
    [(x * 54, y * 54) for y in range(-2, 3) for x in range(-2, 3) if x * x + y * y <= 4]
)
outer = np.array(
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


def plane(uv):
    return np.c_[np.ones(len(uv)), uv / 162.0]


A, B = plane(inner), plane(outer)


def unpack(doc):
    t, gap, x, _ = sensor(doc)
    require(
        doc["path"] == "camera" and len(doc.get("ringReferences", [])) == 8,
        "Faltan testigos 568",
    )
    # Misma comprobación de estado, momentos y referencia que para las zonas internas.
    filler = dict(state="missing", count=0)
    extra = dict(status="noReference")
    other = dict(
        doc,
        references=doc["ringReferences"] + [filler] * 5,
        frames=[dict(r, zones=r["ring"] + [extra] * 5) for r in doc["frames"]],
    )
    y = sensor(other)[2]
    return t, gap, x[:, :, 0], y[:, :8, 0]


def measure(t, gap, z, light, release, correction=True):
    """Se fija el soporte de antemano y se rechazan huecos. Nunca infiere el inicio."""
    ret = dict(t90=None, cruceOptico=None, estado="incompleto")
    require(type(release) is int and release >= 1_000_000, "Origen desconocido")
    pre = t < 1_000_000
    post = (t >= release) & (t <= release + 8_000_000)
    w = pre | post
    s = (t[post] - release) / 1e6
    if pre.sum() < 18 or len(s) < 200 or s[0] > 0.05 or s[-1] < 7.95 or gap[w].any():
        return ret
    x = z[w].copy()
    n = pre.sum()
    if correction:
        r = light[w]
        live = np.isfinite(r).all(0)
        ret["testigos"] = int(live.sum())
        if live.sum() < 6:
            return dict(ret, estado="faltan testigos")
        basis = B[live]
        fit = r[:, live] @ np.linalg.pinv(basis).T
        x -= fit @ A.T
        err = np.sqrt(np.mean((r[:, live] - fit @ basis.T) ** 2, 1))
        ret["residuoExterior"] = float(np.quantile(err, 0.95))
    else:
        err = np.zeros(len(x))
    x -= np.median(x[:n], axis=0)
    amp = -np.median(x[n : n + 2], 0)
    noise = 1.4826 * np.median(abs(x[:n]), axis=0)
    keep = np.isfinite(x).all(0) & (amp > np.maximum(0.18, 12 * noise))
    if keep.sum() < 9 or not keep[6]:
        return dict(ret, estado="color inicial incierto")
    a = amp[keep]
    p = 1 + (x[:, keep] / a).mean(1)
    baseline = 1.4826 * np.median(abs(p[:n] - np.median(p[:n])))
    margin = max(
        0.008, 3 * baseline, 2 * ret.get("residuoExterior", 0.0) / float(np.median(a))
    )
    ret.update(margen=float(margin), zonas=int(keep.sum()))
    if margin >= 0.05:
        return dict(ret, estado="referencia incierta")
    # Centro de mediana simétrica. El cuadro más tardío nunca excede 8 segundos.
    y = np.median(np.lib.stride_tricks.sliding_window_view(p[n:], 7), axis=1)
    sec = s[3:-3]
    if np.max(np.maximum.accumulate(y) - y) > max(0.023, margin * 2):
        return dict(ret, estado="retroceso")
    below = np.flatnonzero(y < 0.90)
    if not len(below) or below[-1] == len(y) - 1:
        return dict(ret, estado="sin cruce")
    k = below[-1] + 1
    if sec[-1] - sec[k] < 0.18 or np.median(y[-5:]) < 0.90 + margin:
        return dict(ret, estado="cruce incierto")
    return dict(ret, estado="candidato óptico", cruceOptico=float(sec[k]))


def analyze(doc, release=None):
    t, gap, x, ring = unpack(doc)
    report = dict(
        uso="Diagnóstico óptico, requiere retirada externa",
        t90=None,
        cuadros=len(t),
        testigosConReferencia=sum(v["state"] == "ready" for v in doc["ringReferences"]),
        cuadrosConSeisTestigos=int((np.isfinite(ring).sum(1) >= 6).sum()),
    )
    if release is not None:
        report["sinCorregir"] = measure(t, gap, x, ring, release, False)
        report["conTestigos"] = measure(t, gap, x, ring, release)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivo", type=Path)
    p.add_argument("--retirada-us", type=int)
    a = p.parse_args()
    try:
        print(
            json.dumps(
                analyze(json.loads(a.archivo.read_text()), a.retirada_us),
                ensure_ascii=False,
                indent=2,
                allow_nan=False,
            )
        )
    except (
        TypeError,
        ValueError,
        KeyError,
        IndexError,
        AttributeError,
        OverflowError,
    ) as e:
        p.error(f"Señal incompatible ({e})")
