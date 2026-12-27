"""Supervisión contrafactual para laboratorio. Nunca se carga al leer una toma.

El simulador expone Δlog(R,G,B) del tejido difuso con luz blanca unitaria
constante y la misma respuesta tonal, antes de ruido, redondeo y compresión.
La referencia de cada sitio es esa misma piel en reposo. No se infiere del
final de la grabación. El objetivo es relativo, no un RGB absoluto.
"""

import desafio594
import dominio596
import fisica590
import numpy as np
import transferencia602


def color(log_rgb):
    """Escala del lector z, con canales 22·Δlog(R/G), 22·Δlog(B/G), 22·Δlog(G)."""
    a = np.asarray(log_rgb)
    if a.shape != (8, 101, 13, 3) or not np.isfinite(a).all():
        raise ValueError("Cambio RGB tisular inválido")
    r, g, b = np.moveaxis(a, -1, 0)
    return (22 * np.stack((r - g, b - g, g), axis=-1)).astype(np.float32)


def family(generator, seed, shift=False):
    """Observaciones originales y objetivo [8,101,13,3] desde la retirada.

    Solo 590 y 596 admiten shift. Las ocho observaciones mantienen su orden
    y no reciben canales nuevos. En los controles puramente ópticos la
    etiqueta es cero, incluso en la copia idéntica de 594.
    """
    outputs = []
    engines = {
        "590": fisica590.family,
        "594": desafio594.family,
        "596": dominio596.family,
        "602": transferencia602.family,
    }
    key = str(generator)
    if key not in engines:
        raise ValueError("Generador desconocido")
    opts = {"shift": shift} if key in ("590", "596") else {}
    fam = engines[key](int(seed), on_tissue=outputs.append, **opts)
    if len(outputs) != 1:
        raise RuntimeError("El generador debe entregar una única referencia")
    return fam, color(outputs[0])
