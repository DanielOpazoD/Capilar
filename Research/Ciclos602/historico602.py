"""Reconstruye las 15.992 filas históricas de 600 con la señal cruda de 21 zonas.

Cada fuente se coteja antes de la conversión a float32. Las capturas inválidas
se conservan como matrices NaN y se excluyen del lector por color o textura.
El vector c588b se reserva a la comparación posterior entre sensores.
"""

import csv
import json
from collections import Counter

import numpy as np
from banco596 import WORK as PRIOR
from banco596 import spatial
from historico600 import BANKS, CSV, ORIGIN, gen, key
from nativo594 import read
from observacion576 import features

from datos602 import WORK

SIZE = 1024
SHAPES = {"z": (121, 21, 3), "q": (121, 21), "pos": (121, 2)}
ROOT = WORK / "historico"


def source(name, row, token):
    if name == "cuadros":
        z, q, pos, reason = read(
            json.loads((ORIGIN / "camara588" / token).read_bytes()),
            row.get("inicioUS") or 4_000_000,
        )
        if reason:
            return tuple(np.full(shape, np.nan) for shape in SHAPES.values())
        return z, q, pos
    hard = name == "adverso" or row.get("variante") == "adversa"
    return gen(token[0], hard)[token[1]]


def recover(name, offset, prior, compare, teacher):
    rows = json.loads((ORIGIN / f"{name}_y.json").read_bytes())
    with np.load(ORIGIN / f"{name}_x.npz", allow_pickle=False) as f:
        original = f["largo"]
    assert len(rows) == len(original)
    cache = {}
    for j, r in enumerate(rows):
        i = j + offset
        row = {
            "id": f"{name}/{r['id']}",
            "grupo": r["grupo"],
            "caso": r["caso"],
            "verdad": r["verdad"],
            "banco": name,
        }
        if row != prior[i]:
            raise ValueError(f"Se alteró el orden o el contenido de la fila {i}")
        token = key(name, r)
        if token not in cache:
            z, q, pos = source(name, r, token)
            valid = np.isfinite(z).all() and np.isfinite(q).all()
            s = spatial(z, q, pos) if valid else np.zeros_like(compare[i])
            old = features(z, q, pos) if valid else np.full_like(original[j], np.nan)
            raw = tuple(a.astype(np.float32) for a in (z, q, pos))
            cache[token] = raw, s, old, valid
        raw, s, old, valid = cache[token]
        if not np.array_equal(s, compare[i]) or not np.array_equal(
            old, original[j], equal_nan=True
        ):
            raise ValueError(f"Señal distinta de la referencia en {row['id']}")
        h = teacher[row["id"]]
        assert int(h["familia"]) == row["grupo"] and h["causa"] == row["caso"]
        assert float(h["t90_programado"] or 0) == (row["verdad"] or 0)
        t = float(h["c588b"] or "nan")
        assert np.isnan(t) or (valid and 0 < t <= 8)
        yield row, raw, t, valid
    print(name, len(rows), "filas,", len(cache), "fuentes verificadas", flush=True)


def save(start, samples, times):
    path = ROOT / f"raw{start // 8:05d}.npz"
    data = {
        k: np.stack(v) for k, v in zip(SHAPES, zip(*samples, strict=True), strict=True)
    }
    for k, shape in SHAPES.items():
        assert data[k].shape == (len(samples), *shape)
        assert data[k].dtype == np.float32
    np.savez(path, **data, c588b=times)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    prior = json.loads((PRIOR / "historico.json").read_bytes())
    with np.load(PRIOR / "historico.npz", allow_pickle=False) as f:
        compare, timing = f["x"], f["c588b"]
    with CSV.open(encoding="utf-8-sig") as f:
        teacher = {
            r["banco"] + "/" + r["id"]: r
            for r in csv.DictReader(f)
            if r["banco"] in BANKS
        }
    assert len(teacher) == len(prior) == len(timing) == len(compare) == 15992
    rows, data, times = [], [], []
    missing = Counter()
    for name in BANKS:
        for row, signal, t, valid in recover(name, len(rows), prior, compare, teacher):
            if not valid:
                missing[name] += 1
            rows.append(row)
            data.append(signal)
            times.append(t)
            if len(data) == SIZE or len(rows) == len(prior):
                start = len(rows) - len(data)
                np.testing.assert_array_equal(times, timing[start : len(rows)])
                save(start, data, timing[start : len(rows)])
                data.clear()
                times.clear()
    assert rows == prior and len({r["id"] for r in rows}) == len(rows)
    assert missing == {"cuadros": 10}
    assert sorted(ROOT.glob("raw*.npz")) == [
        ROOT / f"raw{i // 8:05d}.npz" for i in range(0, len(rows), SIZE)
    ]
    y = np.array([r["verdad"] or 0.0 for r in rows])
    late = np.array([r["caso"] == "pendiente" for r in rows])
    arrival = y > 0
    control = ~arrival & ~late
    assert (arrival.sum(), control.sum(), late.sum()) == (2096, 11864, 2032)
    accepted = np.isfinite(timing)
    assert (arrival & (abs(timing - y) < 0.5)).sum() == 886
    assert (control & accepted).sum() == 181 and not (late & accepted).any()
    (WORK / "historico.json").write_text(json.dumps(rows, allow_nan=False))
    print("Verificadas 15.992 filas, 2.096 llegadas, 11.864 controles y 2.032 tardías.")


if __name__ == "__main__":
    main()
