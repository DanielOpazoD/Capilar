"""Extensión posterior al 227. Conservar todas las decisiones del 220 y revisar solo fechas compartidas."""


def bounded(row):
    prior = row.get("220")
    if not prior:
        return None
    if not row.get("226"):
        return dict(prior)
    return dict(prior, t90=row["226"]["t90"])
