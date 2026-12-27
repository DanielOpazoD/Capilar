"""Comprobación local del archivo del teléfono. El tiempo óptico es solo un diagnóstico de señal."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

STATUSES = {
    "direct",
    "paired",
    "movieClipped",
    "cameraClipped",
    "noReference",
    "weakTexture",
    "ambiguous",
    "mismatch",
    "edge",
    "unstable",
    "lost",
}
GOOD = {"direct", "paired", "movieClipped"}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sensor(doc):
    require(
        doc.get("schema") == "capilar-direct-564"
        and doc.get("path") in ("camera", "paired"),
        "Formato inesperado",
    )
    paired = doc["path"] == "paired"
    rows = doc["frames"]
    require(
        doc["windowUS"] == 1000000
        and len(doc["references"]) == 13
        and 2 <= len(rows) <= 1200,
        "Dimensiones",
    )
    valid = []
    for ref in doc["references"]:
        require(
            ref["state"] in ("ready", "unstable", "missing")
            and type(ref["count"]) is int
            and 0 <= ref["count"] <= len(rows),
            "Referencia inválida",
        )
        valid.append(ref["state"] == "ready")
    t = []
    tm = []
    breaks = []
    x = np.full((len(rows), 13, 3), np.nan)
    m = np.full_like(x, np.nan)
    for j, row in enumerate(rows):
        a = row["cameraUS"]
        require(
            type(a) is int and 0 <= a < 40_000_000 and (not t or t[-1] < a),
            "Orden de tiempo",
        )
        require(
            type(row["gap"]) is bool
            and (j != 0 or not row["gap"])
            and (not t or a - t[-1] <= 50000 or row["gap"]),
            "Hueco sin marcar",
        )
        require(
            len(row["zones"]) == 13 and isinstance(row["issues"], list),
            "Falta una zona",
        )
        t.append(a)
        breaks.append(row["gap"])
        if paired:
            v = row["movieUS"]
            require(
                type(v) is int
                and 0 <= v < 40_005_000
                and abs(a - v) <= 4000
                and (not tm or v > tm[-1]),
                "MOV desalineado",
            )
            tm.append(v)
        else:
            require(row.get("movieUS") is None, "MOV inesperado")
        for k, z in enumerate(row["zones"]):
            state = z["status"]
            require(state in STATUSES, "Estado desconocido")
            if state in GOOD:
                require(
                    valid[k] and ((state == "direct") != paired) and not row["issues"],
                    "Muestra incompatible con el estado de la zona",
                )
            for column, field, needed in [
                (x, "camera", state in GOOD),
                (m, "movie", state == "paired"),
            ]:
                val = z.get(field)
                require((val is not None) == needed, "Muestra incompleta")
                if needed:
                    require(
                        isinstance(val, list)
                        and len(val) == 3
                        and all(
                            type(u) in (int, float)
                            and math.isfinite(u)
                            and abs(u) < 255
                            for u in val
                        ),
                        "Color inválido",
                    )
                    column[j, k] = val
    require(sum(breaks) == doc["gaps"], "Recuento de huecos")
    return np.asarray(t), np.asarray(breaks), x, m


def crossing(t, gap, x, release):
    # Únicamente con retirada conocida. Sin rellenar las muestras ausentes.
    # La prueba de ingeniería compara el logaritmo R/G con su propio reposo.
    require(
        type(release) is int and 1_000_000 <= release < t[-1],
        "Falta una retirada válida",
    )
    rest = x[t < 1_000_000, :, 0]
    post = (t >= release) & (t <= release + 8_000_000)
    stamps = t[post] - release
    z = x[post, :, 0]
    blank = dict(cruceOptico=None, confirmadoEn=None, zonasFijas=0)
    if len(stamps) < 10 or stamps[0] > 50_000:
        return blank

    def noise(col):
        q = col[np.isfinite(col)]
        return 1.4826 * np.median(np.abs(q - np.median(q))) if len(q) >= 12 else np.inf

    sigma = np.array([noise(y) for y in rest.T])
    amp = -z[0]
    keep = np.isfinite(amp) & (amp > np.maximum(0.18, 8 * sigma))
    blank["zonasFijas"] = int(keep.sum())
    if not keep[6] or keep.sum() < 7:
        return blank
    # Mismas zonas y mismo denominador. Requerir continuidad local y
    # evidencia de subida previa al cruce dentro del fragmento observado.
    rel = 1 + z[:, keep] / amp[keep]
    ratio = np.median(rel, axis=1)
    threshold = max(0.003, float(2 * np.median(sigma[keep] / amp[keep])))
    pending = None
    seen_low = False
    for j, (ti, level) in enumerate(zip(stamps, ratio, strict=True)):
        if gap[post][j] or not np.isfinite(level):
            pending = None
            seen_low = False
        if not np.isfinite(level):
            continue
        if level < 0.90:
            pending = None
            seen_low = True
        elif seen_low:
            if pending is None:
                pending = j
            if (
                ti - stamps[pending] >= 250000
                and level - threshold >= 0.9
                and np.mean(rel[j] >= 0.9) >= 0.75
            ):
                return dict(
                    cruceOptico=stamps[pending] / 1e6,
                    confirmadoEn=ti / 1e6,
                    zonasFijas=int(keep.sum()),
                )
    return blank


def analyze(doc, release=None):
    t, gap, x, m = sensor(doc)
    valid = np.isfinite(x[:, :, 0])
    pair = np.isfinite(m[:, :, 0])
    r = dict(
        uso="Investigación óptica. Sin resultado clínico.",
        modo=doc["path"],
        cuadros=len(t),
        huecos=int(gap.sum()),
        zonasConReferencia=sum(q["state"] == "ready" for q in doc["references"]),
        muestrasDirectas=int(valid.sum()),
        pares=int(pair.sum()),
        muestrasSoloCamara=int((valid & ~pair).sum()),
        t90=None,
    )
    if pair.any():
        r["errorRG"] = float(np.median(abs(m[:, :, 0] - x[:, :, 0])[pair]))
    if release is not None:
        r["retiradaExternaUS"] = release
        r["camara"] = crossing(t, gap, x, release)
        if pair.any():
            movie_gaps = np.r_[
                False, np.diff([f["movieUS"] for f in doc["frames"]]) > 50000
            ]
            r["mov"] = crossing(t, gap | movie_gaps, m, release)
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivo", type=Path)
    p.add_argument("--retirada-us", type=int)
    args = p.parse_args()
    try:
        print(
            json.dumps(
                analyze(json.loads(args.archivo.read_text()), args.retirada_us),
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
            )
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        IndexError,
        OverflowError,
    ) as exc:
        p.error(f"Serie incompatible o incompleta ({type(exc).__name__})")
