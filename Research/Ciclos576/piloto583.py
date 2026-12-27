"""Ensayo óptico idealizado, sin interfaz de cámara ni estimación de T90.

El script mantiene el número de muestras, el balance de estados y las escenas
entre métodos. El registro previo incluye la huella del código y la regla.
"""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = {
    "semilla": 5832991,
    "familias": 8192,
    "contraste": 0.011,
    "incremento": 0.008,
    "desacuerdo_relativo": 0.42,
    "un_cambio": "0000000011111111",
    "simetrica": "0110011001100110",
    "regimenes": ["estable", "adverso", "testigo_contaminado"],
}
RESULT = HERE / "Piloto583.json"


def simulate():
    # Una sola ventana abstracta. Los instantes permiten representar la cinética
    # dentro del simulador. No se presupone una cadencia de captura del teléfono.
    n = PLAN["familias"]
    rng = np.random.default_rng(PLAN["semilla"])
    grid = np.linspace(-0.25, 0.25, 16)
    t = 1.0 + grid[None, :, None]

    def col(a, b):
        return rng.uniform(a, b, (n, 1, 1))

    def spectral(a, b):
        return rng.uniform(a, b, (n, 1, 2))

    d = col(1.3, 7.95)
    shape = col(0.68, 1.95)
    amp = col(0.023, 0.072)
    profile = amp * np.concatenate([col(0.12, 0.35), np.ones_like(amp)], axis=2)
    contrast = profile * 10 ** (-((t / d) ** shape))
    transmission = np.exp(contrast)
    held = np.exp(profile * 0.35)
    bg_lin = col(-0.035, 0.035) * (t - 1)
    bg_quad = col(-0.16, 0.16) * (t - 1) ** 2
    inc = col(0.15, 0.36) * np.concatenate([col(0.8, 1.1), np.ones_like(amp)], 2)
    base = col(87, 148) * np.concatenate([col(1, 1.14), np.ones_like(amp)], 2)
    witness_base = col(90, 142) * spectral(0.96, 1.05)
    witness_inc = inc * spectral(0.86, 1.08)
    # Las distintas perturbaciones se comparten entre líneas de comparación.
    # Ganancia espectral común de la cámara, deriva de la luz añadida y ruido.
    angle = col(0, 2 * np.pi)
    wave = np.sin(col(3, 12) * (t - 1) + angle)
    drift = spectral(-0.024, 0.024) * wave + spectral(-0.05, 0.05) * (t - 1)
    step_shift = spectral(-0.016, 0.016)
    frame_shape = (n, len(grid), 2)
    gain_noise = rng.normal(size=frame_shape)
    calibration = rng.normal(size=(n, 1, 2))
    light_error = rng.normal(size=(n, 1, 2))
    noise = rng.normal(size=frame_shape)
    witness_noise = rng.normal(size=frame_shape)
    local_shift = spectral(-0.045, 0.045)
    local_wave = spectral(-0.06, 0.06) * np.cos(col(2, 10) * (t - 1) + angle)
    summary = {}
    for mode in PLAN["regimenes"]:
        adverse = mode != "estable"
        bg = 1 + bg_lin + (bg_quad if adverse else 0)
        factor = 1 + light_error * (0.008 if adverse else 0.001)
        resting = base * inc * (1 + calibration * (0.006 if adverse else 0.002))
        eps = 0.135 if adverse else 0.055
        variants = {}
        for kind in ("un_cambio", "simetrica"):
            h = np.array(list(PLAN[kind]), float)
            assert h.size == len(grid) and h.sum() == len(grid) // 2
            if kind == "simetrica":
                assert np.isclose(grid @ h, 0)
            design = np.column_stack([np.ones_like(h), grid, h, grid * h])
            assert np.linalg.matrix_rank(design) == 4
            projection = np.linalg.pinv(design)
            state = h[None, :, None]
            camera = 1 + (1 if adverse else 0.055) * (
                drift + state * step_shift + gain_noise * 0.002
            )
            lift = state * inc * factor
            low = base * bg * transmission
            real = camera * (low + base * lift * transmission) + eps * noise
            additive = camera * (low + base * lift) + eps * noise
            # La modulación de ambas fuentes puede deberse a una geometría local
            # sin retorno de color del tejido. En ese caso los datos son idénticos.
            shared = (
                camera * (base * transmission * bg + base * lift * transmission)
                + eps * noise
            )
            stall = camera * base * (bg + lift) * held + eps * noise
            assert np.allclose(shared, real, rtol=0, atol=1e-10)
            assert np.array_equal(real[:, h == 0], additive[:, h == 0])
            ref_low = witness_base * (bg + state * witness_inc * factor)
            # En el tercer escenario el testigo tiene su propia respuesta local.
            if mode == "testigo_contaminado":
                ref_low = ref_low * (1 + local_wave + state * local_shift)
            reference = camera * ref_low + eps * witness_noise
            known = witness_base * (1 + state * witness_inc)
            observed = reference / known
            for correction in [False, True]:
                key = kind + ("_con_testigo" if correction else "_solo")
                methods = {}
                for label, image in [
                    ("tejido", real),
                    ("aditiva", additive),
                    ("comun", shared),
                    ("parcial", stall),
                ]:
                    quality = (image.min((1, 2)) > 1) & (image.max((1, 2)) < 254)
                    use = image
                    if correction:
                        quality &= (reference.min((1, 2)) > 1) & (
                            reference.max((1, 2)) < 254
                        )
                        use = image / observed
                    methods[label] = accept(use, base, resting, projection, quality)
                assert np.array_equal(methods["tejido"], methods["comun"])
                variants[key] = methods
        summary[mode] = summarize(variants, d[:, 0, 0])
    return summary


def accept(image, base, resting, projection, quality):
    """Mismos tres umbrales del piloto 574. Igual regresión para ambos diseños."""
    fit = np.einsum("ct,ntk->nck", projection, image)
    color = fit[:, 0] / base[:, 0]
    gain = fit[:, 2] / resting[:, 0]

    def rg(z):
        return np.log(np.maximum(z[:, 1], 1e-8) / np.maximum(z[:, 0], 1e-8))

    optical = rg(color)
    response = rg(gain)
    return (
        quality
        & (gain.min(1) > 0)
        & (color.min(1) > 0)
        & (optical > PLAN["contraste"])
        & (response > PLAN["incremento"])
        & (abs(response - optical) < PLAN["desacuerdo_relativo"] * optical)
    )


def summarize(methods, d):
    result = {}
    for name, values in methods.items():
        record = {k: int(v.sum()) for k, v in values.items()}
        record["tejido_lento"] = int(values["tejido"][d >= 6].sum())
        record["falsos_aditivos_lentos"] = int(values["aditiva"][d >= 6].sum())
        record["solo_tejido"] = int((values["tejido"] & ~values["aditiva"]).sum())
        result[name] = record
    delta = {}
    for k in ["tejido", "aditiva"]:
        change = (
            methods["simetrica_con_testigo"][k].astype(float)
            - methods["un_cambio_solo"][k]
        )
        half = 1.96 * change.std(ddof=1) / np.sqrt(len(change))
        delta[k] = [
            round(100 * v, 3)
            for v in (change.mean(), change.mean() - half, change.mean() + half)
        ]
    return {
        "casos_lentos": int((d >= 6).sum()),
        "aceptaciones": result,
        "diferencias_pp": delta,
    }


def contract():
    return {
        "fuente_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "plan": PLAN,
    }


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["cerrar"]:
        with RESULT.open("x") as file:
            json.dump(contract(), file, indent=2)
    else:
        previous = json.loads(RESULT.read_text())
        record = contract()
        if any(previous[k] != v for k, v in record.items()):
            raise RuntimeError("Código distinto del protocolo registrado")
        record["resultados"] = simulate()
        if "resultados" in previous and record != previous:
            raise RuntimeError("No se reprodujo el resultado original")
        RESULT.write_text(json.dumps(record, indent=2) + "\n")
        print("Regla y controles verificados")
