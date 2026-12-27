"""Proyecciones del comparador 250 sin leer etiquetas ni campaña."""

from lector250 import settings
from color247 import reconstruct
from coherencia249 import features, predict
from reloj250 import design, apply


def state(d, ratio):
    from inferir250 import detalle

    color, model, tree, rule = settings()
    d = dict(d, color=reconstruct(d["fields"], color))
    f = features(d, ratio, detalle(d["x"]))
    f.update(cv=predict(f, model), tree=apply(design(d, f), tree))
    del f["x"], f["clock"]
    f.update(
        profile=d["x"], color=d["color"], aux=d["aux"], geom=d["geom"], start=d["start"]
    )
    return f
