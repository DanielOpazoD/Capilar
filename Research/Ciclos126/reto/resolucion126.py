"""Auditoría de las etiquetas y de la resolución temporal del simulador."""

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from reconstruir126 import deny_reader_files

if __name__ == "__main__":
    sys.addaudithook(deny_reader_files)

import numpy as np
import cierreDeriva126
import luz126

BANKS = ("deriva", "131", "estres")
LIMIT = 0.10


def crossing(t, d):
    """Primer punto en el umbral y cruce lineal sin ajustar la trayectoria."""
    indexes = np.flatnonzero(d <= LIMIT + 1e-10)
    if not len(indexes):
        return None
    j = indexes[0]
    assert j > 0 and d[j - 1] > d[j]
    fraction = np.clip((d[j - 1] - LIMIT) / (d[j - 1] - d[j]), 0, 1)
    return np.array([t[j], t[j - 1] + fraction * (t[j] - t[j - 1])])


def stats(values):
    data = np.asarray(values)
    errors = np.abs(data)
    return dict(
        n=len(errors),
        sesgo_s=float(np.mean(data)),
        absoluto_medio_s=float(errors.mean()),
        absoluto_p95_s=float(np.quantile(errors, 0.95)),
        absoluto_maximo_s=float(errors.max()),
        fuera_de_0_5_s=int(np.sum(errors >= 0.5)),
    )


def audit(bank):
    source = cierreDeriva126 if bank == "deriva" else luz126
    _, arms = source.plan(bank)
    with np.load(luz126.OUT / f"{bank}.npz", allow_pickle=False) as f:
        keys = f["keys"]
        index = {k: i for i, k in enumerate(keys)}
        assert len(keys) == len(index)
        curves = f["canonical"]
        valid = f["valid"]
        # Reproducir el contrato de campo126.truth para las claves con origen estimado.
        ii = np.asarray([index[k] for k in reversed(keys) if valid[index[k]]])
        color = ((f["rgb"][ii] - f["rest"][ii, None]) / 16).reshape(len(ii), 38, 39)
        assert np.isfinite(color).all()
        assert f["d"][ii].shape == (len(ii), 38) and np.isfinite(f["d"][ii]).all()
    seen = set()
    controls = Counter()
    margins = []
    records = defaultdict(list)
    missing = Counter()
    for arm, seeds in arms.items():
        for seed in seeds:
            states, batch = source.scene(bank, arm, seed)
            for (r, h, _, _), rec in zip(states, batch, strict=True):
                key = rec["key"]
                assert key == r["key"] and key not in seen
                seen.add(key)
                clock = np.arange(-round(30 * r["start"]), 301) / 30
                _, _, _, d, target = luz126.src.sim.fields(h, r, clock)
                assert target == rec["T"] == r["goal"]
                # Aislar la discretización temporal del redondeo del archivo.
                # En float32 el valor 0,10 redondea a 0,10000000149.
                curve = np.interp(luz126.GRID, clock, d)
                np.testing.assert_array_equal(curve.astype("f"), curves[index[key]])
                d = d[clock >= 0]
                clock = clock[clock >= 0]
                if target is None:
                    controls[r["case"]] += 1
                    if r["case"] == "nulo":
                        assert np.max(np.abs(d)) < 1e-7
                    else:
                        assert d.min() > LIMIT and curve.min() > LIMIT
                        margins.append(float(d.min()) - LIMIT)
                    continue
                groups = ["todas", "rebote" if r.get("flare") else "sin_rebote"]
                if target >= 6:
                    groups.append("desde_6_s")
                frame = crossing(clock, d)
                assert frame is not None and -1e-7 <= frame[0] - target < 1 / 30 + 1e-6
                sparse = crossing(luz126.GRID, curve)
                for group in groups:
                    records[group, "cuadro_30_Hz"].append(frame[0] - target)
                    records[group, "lineal_30_Hz"].append(frame[1] - target)
                    if sparse is None:
                        missing[group] += 1
                    else:
                        records[group, "muestra_4_Hz"].append(sparse[0] - target)
                        records[group, "lineal_4_Hz"].append(sparse[1] - target)
    assert seen == set(keys)
    return dict(
        videos=len(keys),
        forma_color_valido=list(color.shape),
        controles=dict(controls),
        distancia_minima_control_con_deficit=min(margins),
        recuperaciones_por_grupo={
            g: {
                "sin_cruce_4_Hz": missing[g],
                **{label: stats(v) for (name, label), v in records.items() if name == g},
            }
            for g in sorted({g for g, _ in records})
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    luz126.src.sim.pool_init()
    results = {}
    for bank in BANKS:
        while args.wait and not (luz126.OUT / f"{bank}.npz").exists():
            time.sleep(4)
        results[bank] = audit(bank)
        print(bank, results[bank]["forma_color_valido"], flush=True)
    path = Path(__file__).with_name("Resolucion.json")
    path.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
