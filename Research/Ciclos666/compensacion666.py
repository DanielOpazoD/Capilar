"""Pruebas de estrés óptico de 663C en familias nuevas. Ver Estres666.md."""

import argparse
import csv
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import FunctionType

import dominio596
import fisica590
import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build" / "ciclos666"
FIRST = 14_600_000
COUNT = 256
LAMBDAS = (0.0, 0.25, 1.0, 2.0)
MOTORS = {"590": fisica590, "596": dominio596}
BINS = (1.0, 3.0, 5.0, 6.0, 6.5, 7.0, 7.5, 7.8, 8.0)


def plan():
    return [
        (engine, FIRST + i * COUNT + j)
        for i, engine in enumerate(MOTORS)
        for j in range(COUNT)
    ]


class Gain:
    """Cambia una única tirada RGB sin alterar el estado aleatorio del simulador."""

    def __init__(self, engine, scale):
        self.spec = (0.77, 1.16, 3) if engine == "590" else (0.74, 1.26, 3)
        self.scale = scale
        self.value = None
        self.random = self

    def default_rng(self, *args):
        self.rng = np.random.default_rng(*args)
        return self

    def __getattr__(self, name):
        if name in ("normal", "integers", "choice"):
            return getattr(self.rng, name)
        return getattr(np, name)

    def __call__(self, *args):
        return self.rng.random(*args)

    def uniform(self, *args):
        result = self.rng.uniform(*args)
        if args == self.spec:
            if self.value is not None:
                raise ValueError("Doble intervención")
            self.value = 1 + self.scale * (result - 1)
            return self.value
        return result


def signals(row):
    return tuple(np.asarray(x, dtype=np.float32) for x in row[3:6])


def identical(left, right):
    if len(left) != len(right) or any(
        x.shape != y.shape or x.dtype != y.dtype or x.tobytes() != y.tobytes()
        for x, y in zip(left, right, strict=True)
    ):
        raise ValueError("El par no es idéntico byte a byte")


def scenarios(engine, seed, validate=None):
    """Variar la luz de la mixta antes del sensor y trasladarla a la llegada."""
    module = MOTORS[engine]
    shift = np.random.default_rng([666, seed]).random() < 0.33
    ideal = []
    base = module.family(seed, shift, on_tissue=ideal.append)
    if (
        base[0][0] != "llega"
        or base[6][0] != "mixta"
        or base[0][2][80] < 0.9
        or max(base[6][2]) >= 0.9
    ):
        raise ValueError("La recuperación programada no es válida")
    key = "sensor" if engine == "590" else "camera"
    sensor = getattr(module, key)
    source = module.family
    inputs = {}
    for scale in LAMBDAS:
        gains = Gain(engine, scale)
        capture = []

        def intervene(diffuse, *args, gains=gains, capture=capture):
            if gains.value is None:
                raise ValueError("Falta la ganancia óptica")
            # D es la diferencia espectral ideal de las dos respuestas en log RGB.
            gamma = args[1] if engine == "590" else 1.0
            delta = (ideal[0][0] - ideal[0][6]) / gamma
            for multiplier in (gains.value - 1, gains.value):
                changed = diffuse.copy()
                changed[0, 20:, :13] *= np.exp(delta * multiplier)
                capture.append(sensor(changed, *args))
            return sensor(diffuse, *args)

        # La copia conserva el código original y redefine dos globales locales.
        render = FunctionType(
            source.__code__, {**source.__globals__, "np": gains, key: intervene}
        )
        altered = render(seed, shift, on_tissue=None)
        for i in (0, 6):
            np.testing.assert_array_equal(altered[i][2], base[i][2])
        identical(signals(altered[0]), signals(base[0]))
        mixed = signals(altered[6])
        if scale == 0:
            identical(mixed, signals(base[0]))
        if scale == 1:
            identical(mixed, signals(base[6]))

        def paired(view):
            z, q = view[:2]
            texture = q[0] if engine == "596" or seed % 23 else np.zeros_like(q[0])
            return tuple(
                np.asarray(x, dtype=np.float32) for x in (z[0], texture, base[0][5])
            )

        # En sentido inverso se multiplica después de exp en vez de sumar
        # antes de exp. El último bit del sensor puede diferir por redondeo.
        backward = paired(capture[0])
        for x, y in zip(backward, mixed, strict=True):
            np.testing.assert_allclose(x, y, rtol=0, atol=1e-8)
        if validate is not None:
            validate(scale, backward, mixed)
        inputs[scale] = (mixed, paired(capture[1]))
    return base[0][1], signals(base[0]), inputs


def overshoot(engine, seed):
    """Proyección ideal al segundo 10 en la llegada con compensación unitaria.

    Al sumar la compensación del control a la llegada, el color antes del
    sensor es el doble del de llegada menos el del control, en log RGB.
    """
    shift = np.random.default_rng([666, seed]).random() < 0.33
    ideal = []
    MOTORS[engine].family(seed, shift, on_tissue=ideal.append)
    full, limited = ideal[0][[0, 6]]
    axis = full[0].ravel()
    return float((2 * full[-1] - limited[-1]).ravel() @ axis / (axis @ axis))


def run(item):
    import torch
    from tomar663 import read

    torch.set_num_threads(1)
    engine, seed = item
    t, original, inputs = scenarios(engine, seed)

    def estimate(x):
        return float(read(*x, "663C")[1]["663C"])

    ref = estimate(original)
    result = []
    for scale, (mixed, shared) in inputs.items():
        false = estimate(mixed)
        changed = estimate(shared)
        if scale == 0 and not (ref == false or (math.isnan(ref) and math.isnan(false))):
            raise ValueError("Divergencia al repetir una observación idéntica")
        result.append((engine, seed, scale, t, ref, false, changed))
    return result


def summarize(data):
    for engine in [*MOTORS, "total"]:
        for tag, low, high in (
            ("total", 1, 8),
            ("1-6", 1, 6),
            ("6-8", 6, 8),
            ("7.5-8", 7.5, 8),
        ):
            for scale in LAMBDAS:
                a = [
                    r
                    for r in data
                    if (engine == "total" or engine == r[0])
                    and low <= r[3] < high
                    and r[2] == scale
                ]
                if len({r[1] for r in a}) != len(a) or not a:
                    raise ValueError("Estrato incompleto o duplicado")
                t, ref, false, shared = np.array([r[3:] for r in a]).T
                yield {
                    "motor": engine,
                    "T90_del_par_s": tag,
                    "lambda": scale,
                    "familias": len(a),
                    "llegadasConCifra": np.isfinite(ref).sum(),
                    "aciertos": (abs(ref - t) < 0.5).sum(),
                    "fpMixta": np.isfinite(false).sum(),
                    "fpCercaDelT90Ajeno": (abs(false - t) < 0.5).sum(),
                    "llegadasConMismaLuzConCifra": np.isfinite(shared).sum(),
                    "aciertosMismaLuz": (abs(shared - t) < 0.5).sum(),
                    "aciertaYDescartaMixta": (
                        (abs(ref - t) < 0.5) & np.isnan(false)
                    ).sum(),
                    "aciertaMismaLuzYDescartaMixta": (
                        (abs(shared - t) < 0.5) & np.isnan(false)
                    ).sum(),
                }


def main(workers):
    if not 1 <= workers <= 6:
        raise ValueError("Usar de uno a seis procesos")
    WORK.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(workers) as pool:
        data = [r for batch in pool.map(run, plan(), chunksize=4) for r in batch]
    rows = list(summarize(data))
    with (WORK / "Pares666.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ("motor", "semilla", "lambda", "T90", "llega", "mixta", "llegaConMismaLuz")
        )
        w.writerows(data)
    with (WORK / "Estres666.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=4)
    main(cli.parse_args().workers)
