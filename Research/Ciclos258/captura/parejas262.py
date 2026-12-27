"""Lectura local de Señales 256. No descarga, modifica ni publica registros."""
import argparse
import json
from pathlib import Path

import numpy as np

from auditar262 import require, change, contrasts, compare, pairs

GEOMETRY = [("center", 0, 0), ("topLeft", -.056, -.056), ("topRight", .056, -.056),
            ("bottomLeft", -.056, .056), ("bottomRight", .056, .056),
            ("near", 0, .2), ("far", 0, .36)]


def matrix(frames, hardware=False):
    result = []
    for f in frames:
        row = f["colors"]
        require(len(row)==7, "Regiones")
        green = []
        for c in row:
            require(all(0 <= c[k] <= 255 for k in "rgb"), "Rango RGB")
            require(all(type(c[k]) is int and 0 <= c[k] <= 1521 for k in
                        ("greenLow", "greenHigh", "redHigh")), "Recorte")
            clipping = c["greenLow"]+c["greenHigh"]
            require(clipping <= 1521, "Recorte de verde")
            green.append(c["g"] if c["g"] > 0 and 20*clipping < 1521 else np.nan)
        if hardware:
            s = f["settings"]
            require(0 <= s["lens"] <= 1 and all(np.isfinite(s[k]) and s[k] > 0
                    for k in ("exposureSeconds","iso","redGain","greenGain","blueGain")),
                    "Datos de cámara")
            require(all(type(s[k]) is bool for k in
                    ("exposureLocked", "whiteBalanceLocked", "focusLocked")), "Bloqueos")
        result.append(green)
    return np.array(result)


def clock(frames):
    stamps = [f["us"] for f in frames]
    require(all(type(t) is int and 0 <= t < 40005000 for t in stamps), "Tiempo")
    t = np.array(stamps, dtype=np.int64)
    require(np.all(np.diff(t)>0), "Reloj no monótono")
    return t


def external(data, t):
    # Debe estar calibrado y sincronizado por separado. No busca el desfase óptimo.
    require(data["schema"] == "external-green-v1" and data["synchronized"] is True and
            data["calibrated"] is True, "Falta sincronización o calibración externa declarada")
    rows = data["frames"]
    require(2 <= len(rows) <= 5000, "Cantidad de cuadros externos")
    te = clock(rows)
    values = np.array([f["green"] for f in rows], float)
    require(values.shape == (len(te),7) and np.all((values>0)&(values<=255)), "Verde externo")
    at = np.searchsorted(te, t)
    right, left = np.minimum(len(te)-1, at), np.maximum(at-1,0)
    idx = np.where(abs(te[right]-t)<abs(te[left]-t), right, left)
    keep = abs(te[idx]-t) <= 4000
    require(keep.sum()>=2 and np.all(np.diff(idx[keep])>0), "Muestras externas insuficientes o reutilizadas")
    out = np.full((len(t),7), np.nan)
    out[keep] = contrasts(values[idx[keep]])
    return out, int(keep.sum())


def analyze(report, ref=None):
    require(report["version"]==256 and (report["width"], report["height"],
            report["pixelsPerRegion"]) == (1080,1920,1521), "Versión o formato")
    require([(r["name"], r["dx"], r["dy"]) for r in report["regions"]] == GEOMETRY,
            "Posiciones incompatibles")
    a, b = report["direct"], report["decoded"]
    require(2<=len(a)==len(b)<=1200, "Parejas")
    t, v = clock(a), clock(b)
    offset = int(np.max(np.abs(t-v)))
    require(t[0]==0 and t[-1]<40000000 and report["maximumOffsetUS"]==offset<=4000, "Desfase")
    gaps = np.maximum(np.diff(t),np.diff(v))>50000
    require(int(gaps.sum())==report["gaps"] and report["cameraDrops"]>=0, "Discontinuidades")
    src = contrasts(matrix(a, hardware=True))
    dst = contrasts(matrix(b))
    locked = np.array([all(f["settings"][k] for k in ("exposureLocked", "focusLocked",
                                                       "whiteBalanceLocked")) for f in a])
    require((~locked).sum()==report["unlocked"], "Resumen de bloqueo")
    links = [(j,k) for j,k in pairs(t/1e6) if not gaps[j:k].any()]
    usable = [(j,k) for j,k in links if locked[j:k+1].all()]
    ad, bd = change(src, usable), change(dst, usable)
    out = dict(pairs=len(t), offsetUS=offset, gaps=int(gaps.sum()), cameraDrops=report["cameraDrops"],
               unlockedFrames=report["unlocked"], windows=len(links), lockedWindows=len(usable),
               paired=compare([ad],[bd]), reference=None)
    if ref is not None:
        signal, count = external(ref, t)
        refdiff = change(signal, usable)
        common = np.isfinite(refdiff) & np.isfinite(ad) & np.isfinite(bd)
        require(common.any(), "No hay ventanas externas válidas y compartidas")
        truth = np.where(common, refdiff, np.nan)
        out["reference"] = dict(matched=count, direct=compare([truth],[ad]),
                                decoded=compare([truth],[bd]))
    return out


def load(path):
    require(path.is_file() and path.stat().st_size < 8000000, "Archivo ausente o demasiado grande")
    return json.loads(path.read_bytes())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("registro", type=Path, help="JSON exportado por Señales 256")
    p.add_argument("--referencia", type=Path, help="Verde externo sincronizado y calibrado")
    args = p.parse_args()
    result = analyze(load(args.registro), load(args.referencia) if args.referencia else None)
    print(json.dumps(result, indent=2, allow_nan=False))
