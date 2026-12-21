"""Auditar desde matrices de errores, sin fotos, videos, OpenCV ni acceso de red."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SETS = ("piloto", "prueba", "video")
PLANS = {"base": (0, 2), "soloColor": (0, 3), "soloRegistro": (1, 2), "ambos": (1, 3)}


def mean(x):
    valid = x[np.isfinite(x)]
    if not len(valid):
        return None
    return round(float(np.mean(valid)), 7)


def contrast(a, t90, delta):
    # El reloj es el de la trayectoria completa. Se conserva la dependencia
    # entre ramas y la falta de información en pares no observables.
    idx = np.ceil((t90 + delta) * 4).astype(int) - 2
    values = a[np.arange(len(t90)), idx]
    diff = values[:, 1] - values[:, 0]
    return {
        "pares": len(diff),
        "legibles": int(np.isfinite(diff).sum()),
        "positivos": int((diff > 0).sum()),
        "empates": int((diff == 0).sum()),
        "inversos": int((diff < 0).sum()),
    }


def condition(scores, truth, t90):
    common = np.isfinite(scores[..., 0]).all(axis=-1)
    out = {"n": int(truth.size), "comunes": int(common.sum())}
    for method, (model, col) in PLANS.items():
        pos = scores[..., model, :]
        v = pos[..., col]
        visible = np.isfinite(v)
        miss = visible & ((pos[..., 0] >= 1) | (pos[..., 1] >= 2))
        err = np.abs(v - truth)
        hit = (err < 0.010) & ~miss
        if method == "base":
            previous = hit
            failed = miss
            assert previous.shape == truth.shape
        gain = hit.sum((1, 2)) - previous.sum((1, 2))
        out[method] = {
            "legibles": int(visible.sum()),
            "malPosicionados": int(miss.sum()),
            "erroresGeometricosNuevos": int((miss & ~failed).sum()),
            "aciertos": int(hit.sum()),
            "ganan": int((gain > 0).sum()),
            "pierden": int((gain < 0).sum()),
            "empatan": int((gain == 0).sum()),
            "errorColor": mean(err),
            "errorColorComun": mean(err[common]),
            "errorGeometricoMedianoPromedio": mean(pos[..., 0]),
            "ordenMasMedio": contrast(v, t90, 0.5),
            "ordenMasUno": contrast(v, t90, 1),
        }
    return out


def controls(x):
    assert x.shape[-1] == 2
    return {
        "n": int(x[..., 0].size),
        "base": int(x[..., 0].sum()),
        "ambos": int(x[..., 1].sum()),
        "nuevos": int((x[..., 1] & ~x[..., 0]).sum()),
    }


def hybrid(bank, name):
    s, d, t, g, swap = (
        bank[f"{name}_{k}"] for k in ("scores", "truth", "t90", "glove", "swap")
    )
    n = {"piloto": 30, "prueba": 40}[name]
    assert s.shape == (n, 2, 40, 2, 2, 2, 4) and d.shape == (n, 40, 2)
    assert t.shape == g.shape == (n,) and swap.shape == (n, 2, 40, 2)
    assert np.isfinite(t).all() and np.all((t > 1.5) & (t < 8))
    assert not np.isinf(s).any() and np.isfinite(d).all()
    assert np.all(np.diff(d, axis=1) <= 0)
    assert np.all((d[:, -1, 0] < 0.1 * d[:, 0, 0]) & (d[:, -1, 1] > 0.1 * d[:, 0, 1]))
    assert np.all(
        (d[:, -1, 1] >= 0.104 * d[:, 0, 1]) & (d[:, -1, 1] <= 0.132 * d[:, 0, 1])
    )
    assert np.array_equal(np.isfinite(s).all(-1), np.isfinite(s).any(-1))
    assert np.all(np.isnan(s[..., 0, 0]) | np.isfinite(s[..., 1, 0]))
    for i in range(n):
        same = d[i, :, 0] == d[i, :, 1]
        assert np.array_equal(s[i, :, same, 0], s[i, :, same, 1], equal_nan=True)
    out = {"personas": n, "guante": int(g.sum()), "lentos": int((t >= 6).sum())}
    for i, key in enumerate(["directo", "h264"]):
        item = {
            "oculto": controls(np.isfinite(s[:, i, 0, 0, :, :, 0])),
            "borde": controls(np.isfinite(s[:, i, 1, 0, :, :, 0])),
            "sustitucion": controls(swap[:, i, 1:]),
        }
        for j, luz in enumerate(["luz", "reflejo"]):
            item[luz] = condition(s[:, i, 2:, :, j], d[:, 2:], t)
            item[luz + "Lento"] = condition(
                s[t >= 6, i, 2:, :, j], d[t >= 6, 2:], t[t >= 6]
            )
        out[key] = item
    return out


def clips(bank):
    data = bank["video"]
    assert data.shape == (18, 6, 2, 4) and not np.isinf(data).any()
    common = np.isfinite(data[..., 0]).all(-1)
    out = {"archivos": len(data), "n": int(common.size), "comunes": int(common.sum())}
    for key, (model, col) in PLANS.items():
        a = data[..., model, :]
        movement = np.linalg.norm(a[..., :2], axis=-1)
        delta = np.abs(a[..., col])
        out[key] = {
            "pares": int(np.isfinite(delta).sum()),
            "distancia": mean(movement),
            "distanciaComun": mean(movement[common]),
            "cambio": mean(delta),
            "cambioComun": mean(delta[common]),
            "estables": int(((delta < 0.010) & (movement < 1)).sum()),
        }
    return out


def freeze(source):
    data = {}
    for name in SETS:
        with np.load(source / (name + ".npz"), allow_pickle=False) as f:
            if name == "video":
                field = f["field"]
                data["video"] = field[:, :, 1] - field[:, :, 0]
            else:
                data.update(
                    {
                        name + "_" + key: f[key]
                        for key in ("scores", "truth", "t90", "glove", "swap")
                    }
                )
    np.savez_compressed(HERE / "Datos.npz", **data)


def run():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    p = argparse.ArgumentParser()
    p.add_argument("--exportar", type=Path)
    args = p.parse_args()
    for line in (HERE / "Sello.txt").read_text().splitlines():
        expected, path = line.split()
        assert hashlib.sha256((HERE / path).read_bytes()).hexdigest() == expected, path
    if args.exportar:
        freeze(args.exportar)
    path = HERE / "Datos.npz"
    with np.load(path, allow_pickle=False) as f:
        stats = {name: hybrid(f, name) for name in SETS[:2]}
        stats["video"] = clips(f)
        stats["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    result = HERE / "Resultados.json"
    if args.exportar:
        result.write_text(json.dumps(stats, indent=2, allow_nan=False) + "\n")
    assert stats == json.loads(result.read_text())
    print(
        "235 y 238 correctos. Se verificaron protocolo, registro, pares y resultados."
    )


if __name__ == "__main__":
    run()
