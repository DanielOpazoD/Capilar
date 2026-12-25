"""El lector consume únicamente señales medidas. El caso y los tiempos de referencia se guardan aparte."""

import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from anillo568 import measure
from banco571 import family, BLOCKS
from observacion570 import WORK, features


def legacy(z):
    # Adaptar la frecuencia en ambas ventanas por separado, sin inventar información nueva.
    def resample(a, n):
        k = np.arange(n) / 3
        i = k.astype(int)
        f = (k - i)[:, None]
        return (1 - f) * a[i] + f * a[np.minimum(i + 1, len(a) - 1)]

    values = np.r_[resample(z[:20, :, 0], 30), resample(z[20:, :, 0], 241)]
    t = np.rint(np.r_[np.arange(30), 120 + np.arange(241)] * 1e6 / 30).astype(int)
    return measure(t, np.zeros(len(t), bool), values[:, :13], values[:, 13:], 4000000)


def unit(seed, shift, other):
    rows = []
    transfer = next(family(other, shift))
    for case, d, _, z, q, g in family(seed, shift):
        s = legacy(z)
        # En la permutación se cambia TODO el registro inercial por el de otra familia.
        # Se incluye en cada comparación el cambio en la regresión de la señal.
        x = features(z, q, g)
        y = features(z, q, transfer[-1])
        empty = features(z, q, np.full_like(g, np.nan))
        rows.append(
            (
                x,
                y,
                empty,
                dict(
                    id=f"{seed}.{len(rows)}",
                    grupo=int(seed),
                    caso=case,
                    verdad=d or None,
                    previo=s["cruceOptico"],
                    estado568=s["estado"],
                ),
            )
        )
    return rows


def create(name):
    start, n = BLOCKS[name]
    assert name in ("calibra", "ensayo", "cambio")
    seeds = np.arange(start, start + n)
    with ProcessPoolExecutor(4) as pool:
        data = list(
            pool.map(
                unit,
                seeds.tolist(),
                [name == "cambio"] * n,
                np.roll(seeds, 37).tolist(),
                chunksize=6,
            )
        )
    x, y, e, rows = zip(*(row for family_rows in data for row in family_rows))
    np.savez(WORK / f"{name}_x.npz", x=x, swap=y, empty=e)
    (WORK / f"{name}_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), "señales", flush=True)


if __name__ == "__main__":
    for name in ["ensayo", "cambio", "calibra"]:
        create(name)
