"""Auditoría local de Capilar 241. Solo requiere NumPy y los archivos de la carpeta."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LIGHT = ["fija", "deriva", "reflejo", "soloVerde"]
LAYOUT = ["trece", "mapa"]
MODES = ["directo", "cerca", "lejos", "azul", "adaptativo"]


def avg(values):
    finite = values[np.isfinite(values)]
    return round(float(np.mean(finite, dtype=float)), 7) if finite.size else None


def compare(a, threshold, geo=None):
    out = {}
    common = np.isfinite(a).all(0)
    errors = abs(a)
    hits = errors < threshold
    if geo is not None:
        hits &= geo < 1.0
    diff = hits[1].reshape(len(hits[1]), -1).sum(1) - hits[0].reshape(
        len(hits[0]), -1
    ).sum(1)
    out["n"] = int(common.size)
    out["comunes"] = int(common.sum())
    out["ganan"] = int((diff > 0).sum())
    out["empatan"] = int((diff == 0).sum())
    out["pierden"] = int((diff < 0).sum())
    for i, key in enumerate(LAYOUT):
        out[key] = {
            "legibles": int(np.isfinite(a[i]).sum()),
            "aciertos": int(hits[i].sum()),
            "error": avg(errors[i]),
            "errorComun": avg(errors[i][common]),
        }
    return out


def hybrid(file, name):
    s = file[name + "_scores"]
    failures = file[name + "_invalid"]
    n = 30 if name == "piloto" else 40
    assert s.shape == (n, 19, 4, 2, 41, 7)
    assert failures.shape == (n, 3, 2, 2)
    assert not np.isinf(s).any()
    assert np.array_equal(np.isfinite(s[..., 0]), np.isfinite(s[..., 1]))
    assert np.array_equal(np.isfinite(s[..., 0]), np.isfinite(s[..., 5]))
    for j in (2, 3, 4, 6):
        assert not np.any(np.isfinite(s[..., j]) & np.isnan(s[..., 0]))
    out = {"personas": n, "controles": failures.sum(0).tolist()}
    for l, label in enumerate(LIGHT):
        data = s[:, :, l].transpose(2, 0, 1, 3, 4)
        geo = data[..., 0]
        result = {"posicion": compare(geo, 1.0), "sinAfin": compare(data[..., 5], 1.0)}
        for k, j in zip(MODES, [1, 2, 3, 4, 6], strict=True):
            result[k] = compare(data[..., j], 0.015, geo)
        out[label] = result
    return out


def field(file):
    array = file["video_delta"]
    assert array.shape == (18, 6, 2, 6)
    assert not np.isinf(array).any()
    return {
        name: compare(array[..., i].transpose(2, 0, 1), 0.015)
        for i, name in enumerate(MODES)
    }


def seal(source):
    values = {}
    for name in ("piloto", "prueba", "video", "apoyo"):
        with np.load(source / (name + ".npz"), allow_pickle=False) as f:
            for key in (
                ["scores", "invalid"]
                if name in ("prueba", "piloto")
                else ["delta"]
                if name == "video"
                else ["control"]
            ):
                values[name + "_" + key] = f[key]
    np.savez_compressed(HERE / "Datos.npz", **values)


def run():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    p = argparse.ArgumentParser()
    p.add_argument("--exportar", type=Path)
    args = p.parse_args()
    for line in (HERE / "Sello.txt").read_text().splitlines():
        digest, name = line.split()
        assert digest == hashlib.sha256((HERE / name).read_bytes()).hexdigest()
    if args.exportar:
        seal(args.exportar)
    data = HERE / "Datos.npz"
    with np.load(data, allow_pickle=False) as f:
        result = {name: hybrid(f, name) for name in ("piloto", "prueba")}
        result["video"] = field(f)
        a = f["apoyo_control"]
        assert a.shape == (30, 8, 3, 2, 2) and a.dtype == np.bool_
        assert not np.any(a[..., 1] & ~a[..., 0])
        result["posterior"] = a.sum((0, 1)).tolist()
        result["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
    output = HERE / "Resultados.json"
    if args.exportar:
        output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    assert result == json.loads(output.read_text())
    print(
        "241 verificado. Se reconstruyeron resultados y controles desde matrices sin imágenes."
    )


if __name__ == "__main__":
    run()
