"""Prueba adicional de cámaras congeladas bajo una deriva de luz fuera del ajuste."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
from decision611 import decide
from evaluar618 import measures
from generar612 import preparar
from inferir616 import predict as spatial
from reconstruir610 import restore
from transferencia602 import family

import luz627
from decision628 import read
from fusion625 import estimate
from inferir625 import predict
from referencia625 import WORK, reference


def project(obs):
    """Sonda exploratoria. Proyección ortogonal a la huella cromática inicial.

    Cada toma se procesa por separado. La tendencia de temperatura se aproxima
    por una dirección cálida-fría fija. El verde y la textura no se tocan.
    """
    z = obs["z"].copy()
    chroma = z[:, 20:, :, :2]
    seed = chroma[:, 0, :13].mean(1) - chroma[:, 0, 13:].mean(1)
    angle = seed[:, 1] / np.minimum(seed[:, 0], -0.08)
    angle = angle.clip(-0.3, 2)[:, None, None]
    # Si la variación es paralela al eje inicial, este estimador vale cero.
    field = (angle * chroma[:, :, :, 0] - chroma[:, :, :, 1]) / (angle + 1.3)
    # Suavizar el contraste ambiental en el tiempo para conservar las
    # componentes rápidas del captor. El primer instante es el ancla.
    field -= field[:, :1].copy()
    t = np.arange(field.shape[1])
    kernel = np.exp(-0.5 * ((t[:, None] - t[None, :]) / 2.5) ** 2)
    kernel /= kernel.sum(1, keepdims=True)
    change = kernel @ field
    change -= change[:, :1].copy()
    chroma -= change[..., None] * np.array([1, -1.3])
    return dict(obs, z=z)


def pair(obs):
    args = [obs[k] for k in ("z", "q", "pos")]
    # No contaminar las cachés de otras pruebas. Ninguna identidad entra al lector.
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "exposicion"
        root.mkdir()
        np.savez(root / "raw00000.npz", **obs)
        preparar(root.name, work=root.parent, workers=1)
        with np.load(root.parent / "exposicion_607.npz") as f:
            old = [f[k] for k in ("t", "score", "valid")]
    out = []
    for i in range(0, len(args[0]), 128):
        sl = slice(i, i + 128)
        x = [a[sl] for a in args]
        color, _ = restore(*x, device=os.environ.get("CAPILAR_610", "cpu"))
        n = spatial(*x, device=os.environ.get("CAPILAR_616", "cpu"), camera=True)
        a = reference(*(b[sl] for b in old), color, n)
        f, _ = predict(*x, device=os.environ.get("CAPILAR_624", "cpu"))
        d, r = estimate(a, f)
        out.append(
            (
                a["b"],
                read(a, f, "629"),
                a["v"],
                a["s"] > 0.58,
                np.isfinite(decide(a["t"], a["s"], a["v"], color, "612R")),
                f["t"],
                f["score"],
                d,
                r,
            )
        )
    return [np.concatenate(items) for items in zip(*out)]


def main():
    torch.set_num_threads(2)
    if not (WORK / "luzAislada" / "normal.npz").is_file():
        luz627.generate()
    preds = {k: pair(luz627.observations(k)) for k in luz627.CAMERAS}
    preds["exploracion"] = pair(project(luz627.observations("perturbada")))
    rows = []
    for seed in range(luz627.START, luz627.START + luz627.FAMILIES):
        for i, (kind, d, curve, *_) in enumerate(family(seed)):
            late = (
                float(np.interp(0.9, curve, np.arange(101) / 10))
                if kind == "pendiente"
                else None
            )
            rows.append(
                {
                    "id": f"{seed}.{i}",
                    "grupo": seed,
                    "caso": kind,
                    "verdad": d or None,
                    "tardio": late,
                    "serie": "deriva",
                }
            )
    if not np.array_equal(luz627.labels()["id"], [r["id"] for r in rows]):
        raise ValueError("Referencias no alineadas")
    results = {}
    for name, (b, d, v, good, base, time, score, clock, r) in preds.items():
        t = np.array([a["verdad"] or 0.0 for a in rows])
        p = t > 0
        raw = abs(time[p] - t[p])
        results[name] = {
            "diagnostico": {
                "soporte": int(v[p].sum()),
                "pasan607": int((v & p & good).sum()),
                "pasan612R": int((base & p).sum()),
                "mae624sinSeleccion": float(raw.mean()),
                "aciertos624sinSeleccion": int((raw < 0.5).sum()),
                "medianaVoto624": float(np.median(score[p])),
                "candidatosEnVentana": int((v & p & (clock > 0) & (clock <= 8)).sum()),
                "puntuacionAlta": int((v & p & (r > 2.4)).sum()),
            }
        }
        print(results[name])
        for mode, v in (("621", b), ("629", d)):
            m = measures(rows, v, b, "621")
            results[name][mode] = m
            r = m["tramos"]["todas"]
            print(
                name,
                mode,
                r["cifras"],
                r["estricto"],
                m["fp"],
                m["fpNuevo"],
                m["anticipa"],
                m["anticipaNueva"],
            )
    (WORK / "Estres629.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
