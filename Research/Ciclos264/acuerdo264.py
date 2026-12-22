"""Reproduce sin consultar las etiquetas el acuerdo exploratorio de la ronda anterior."""
from acuerdo263 import intersect


def event(row):
    return intersect(row.get("256"), row.get("262"))
