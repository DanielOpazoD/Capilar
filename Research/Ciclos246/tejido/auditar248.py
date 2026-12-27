"""Auditoría fuera del repositorio sin fotos, localizadores ni acceso de red."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
METHODS = ["original", "cuatro", "estricto", "recupera"]
SCENES = [
    "libre",
    "debil",
    "intenso",
    "brillo",
    "centroPiel",
    "centroGuante",
    "mediaPiel",
    "medioGuante",
    "bordePiel",
    "bordeGuante",
    "sustitucion",
    "contralateral",
    "cubierto",
]


def avg(a):
    good = a[np.isfinite(a)]
    return round(float(np.mean(good)), 7) if len(good) else None


def hybrid(f, prefix):
    x = f[prefix + "_scores"]
    same = f[prefix + "_same"]
    n = 12 if prefix == "piloto" else 36
    assert x.shape == (n, 8, 13, 4, 6) and same.shape == (n,)
    assert not np.isinf(x).any()
    assert np.isin(x[..., 0], [0, 1]).all()
    assert np.equal(np.isfinite(x[..., 1:5]), x[..., 0, None].astype(bool)).all()
    assert np.all(x[..., 2][np.isfinite(x[..., 2])] >= 0)
    assert np.all(x[..., 1, 0] <= x[..., 0, 0]) and np.all(x[..., 2, 0] <= x[..., 1, 0])
    assert np.all(x[..., 2, 0] <= x[..., 3, 0])
    assert np.all(x[..., 3, 0] <= x[..., 0, 0])
    out = {"personas": n, "mismoDedo": int(same.sum()), "posesPorCondicion": 8 * n}
    common = x[:, :, :, :, 0].all(3)
    for m, method in enumerate(METHODS):
        z = x[:, :, :, m]
        accepted = z[..., 0] > 0
        overlap = z[..., 2] > 0
        bad = accepted[:, :, [4, 5, 6, 7, 10, 11, 12]]
        good = accepted & (z[..., 3] < 1) & (abs(z[..., 4]) < 0.015)
        diff = good[:, :, :3].sum((1, 2)) - (
            (x[:, :, :3, 0, 3] < 1) & (abs(x[:, :, :3, 0, 4]) < 0.015)
        ).sum((1, 2))
        row = {
            "limpias": int(accepted[:, :, :3].sum()),
            "aciertos": int(good[:, :, :3].sum()),
            "mejoran": int((diff > 0).sum()),
            "empeoran": int((diff < 0).sum()),
            "fallos": int(bad.sum()),
            "fallosEnPersonas": int(bad.any((1, 2)).sum()),
            "bordesContaminados": int(overlap[:, :, 8:10].sum()),
            "personasConBordeContaminado": int(overlap[:, :, 8:10].any((1, 2)).sum()),
        }
        for j, label in enumerate(SCENES):
            case = z[:, :, j]
            score = {
                "lecturas": int(accepted[:, :, j].sum()),
                "contaminadas": int(overlap[:, :, j].sum()),
                "puntosContaminados": int(np.nansum(case[..., 2])),
            }
            if j < 4:
                score.update(
                    {
                        "aciertos": int(good[:, :, j].sum()),
                        "errorPosicion": avg(case[..., 3]),
                        "errorVerde": avg(abs(case[..., 4])),
                        "errorVerdeAzul": avg(abs(case[..., 5])),
                        "aciertosVerdeAzul": int(
                            ((abs(case[..., 5]) < 0.015) & (case[..., 3] < 1)).sum()
                        ),
                        "errorVerdeComun": avg(abs(case[..., 4][common[:, :, j]])),
                        "comunes": int(common[:, :, j].sum()),
                    }
                )
            row[label] = score
        out[method] = row
    return out


def video(f):
    accepted = f["video_accept"]
    delta = f["video_delta"]
    assert accepted.shape == (18, 6, 9, 4) and delta.shape == (18, 6, 4, 2)
    assert np.array_equal(
        np.isfinite(delta[..., 0]), accepted[:, :, 0] & accepted[:, :, 1]
    )
    common = accepted[:, :, :2].all((2, 3))
    out = {"archivos": 18, "cuadros": 108, "comunes": int(common.sum())}
    for i, method in enumerate(METHODS):
        d = abs(delta[:, :, i])
        z = {"porCondicion": accepted[..., i].sum((0, 1)).tolist()}
        for j, name in enumerate(["verde", "verdeAzul"]):
            values = d[..., j]
            z[name] = {
                "pares": int(np.isfinite(values).sum()),
                "error": avg(values),
                "errorComun": avg(values[common]),
                "estables": int((values < 0.015).sum()),
            }
        out[method] = z
    return out


def posterior(f):
    r = f["secuencias_records"]
    assert r.shape == (18, 6, 5, 3)
    assert np.all(r[..., 1] <= r[..., 2])
    assert (r[:, :2] == r[:, :2, :1]).all()
    return {
        "claras": r[:, :, 0].sum((0, 1)).tolist(),
        "intrusiones": r[:, 2:, 1:].sum((0, 1)).tolist(),
    }


def save(directory):
    arrays = {}
    for k, parts in [
        ("piloto", ["scores", "same"]),
        ("prueba", ["scores", "same"]),
        ("video", ["accept", "delta"]),
        ("secuencias", ["records"]),
    ]:
        with np.load(directory / (k + ".npz"), allow_pickle=False) as f:
            arrays.update({k + "_" + name: f[name] for name in parts})
    np.savez_compressed(ROOT / "Datos.npz", **arrays)


def run():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    p = argparse.ArgumentParser()
    p.add_argument("--exportar", type=Path)
    args = p.parse_args()
    for line in (ROOT / "Sello.txt").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    if args.exportar:
        save(args.exportar)
    path = ROOT / "Datos.npz"
    with np.load(path, allow_pickle=False) as f:
        result = {
            "piloto": hybrid(f, "piloto"),
            "prueba": hybrid(f, "prueba"),
            "video": video(f),
            "posterior": posterior(f),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    output = ROOT / "Resultados.json"
    if args.exportar:
        output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    assert result == json.loads(output.read_text())
    print("248 verificado. Sello, matrices, controles y estabilidad reproducidos.")


if __name__ == "__main__":
    run()
