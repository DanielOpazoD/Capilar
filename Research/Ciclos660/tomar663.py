"""Entrada compartida por el lector individual y la auditoría en CPU."""

import inferir631
import inferir638
import inferir645
import inferir654
import lector627
import numpy as np
import perfil656
from huella647 import spatial

import color660
import decision663
import inferir661


def read(z, q, pos, mode, capture=None):
    out = {m: np.nan for m in decision663.MODES}
    if mode not in out:
        raise ValueError("No se reconoce el lector")

    def measure(a, f, args, _parts, name, old):
        g, _ = inferir631.predict(*args)
        h, _ = inferir638.predict(*args)
        k, _ = inferir645.predict(*args)
        u, parts, new = inferir654.predict(*args)
        fusion, w, c = color660.combine(old, new, *args)
        v, curves = inferir661.predict(*args)
        scores = decision663.candidates(
            a, f, g, h, k, spatial(args[0]), u, perfil656.extract(*args), v, c
        )
        for key, value in scores.items():
            out[key] = float(value[0])
        if capture is not None:
            capture((new[0], fusion[0], curves[0]))
        before = out["657P"]
        after = out[name]
        if not np.isnan(after) and not (0 < after <= 8):
            raise ValueError("Cruce fuera de la ventana de medida")
        info = {
            "decision657P": "con cifra" if np.isfinite(before) else "sin cifra",
            "nuevaMedicion": bool(np.isnan(before) and np.isfinite(after)),
            "medicionRetirada": bool(np.isfinite(before) and np.isnan(after)),
            "pesoMedia654": float(w[0]),
            "margenFrenteASombra": float(v["shadow"][0]),
            "margenFrenteAMixta": float(v["relative"][0]),
            "dispersionTemporal661_s": float(v["dt"][0]),
            "dispersionRedes654_s": float(u["dt"][0]),
            "interpretacionMargenes": "Un margen positivo favorece tejido frente a sombra o llegada frente a mixta. No son probabilidades calibradas.",
            "errorDeCierre": float(
                abs(parts[0].sum(1) - z[20:, :13, 0].mean(1)).mean()
            ),
        }
        return after, parts, info

    result = lector627.process(z, q, pos, mode, measure, include_color=True)
    return result, out
