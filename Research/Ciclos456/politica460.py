"""Revisión temporal y ampliación por evidencia concordante, un solo vídeo."""

from statistics import median

INPUTS = (
    "valid",
    "448",
    "net",
    "new",
    "gpu",
    "shape",
    "track",
    "origin",
    "before435",
    "time438",
    "time435",
    "quality",
    "lost434",
    "loss417",
    "gapEnd",
    "gap8",
)


def registration(t):
    return bool(
        t
        and t["score"] is not None
        and t["score"] >= 0.45
        and t["support"] >= 0.65
        and t["drift"] is not None
        and t["drift"] <= 4
    )


def reader(row, adjust=True, expand=True, loss=True, tracking=True):
    r = {k: row[k] for k in INPUTS}
    if not r["valid"]:
        return None, "sin seguimiento"
    prior = r["448"]
    g, s = r["gpu"], r["shape"]
    if prior:
        if not adjust or prior["side"] == 1:
            return prior, "lectura conservada"
        t = prior["t"]
        guide = median([r["before435"], r["time438"], r["time435"]])
        if g["gain"] > 0.95 and g["point"] >= 6 and (not loss or g["error"] <= 0.025):
            guide = g["point"]
        delta = max(-0.5, min(0.5, guide - t))
        point = t + 0.5 * delta
        if 0 < point < 8:
            return dict(
                prior, t=point, at=max(prior["at"], r["origin"] + 9.9)
            ), "revisión temporal"
        return prior, "frontera conservada"
    if not expand:
        return None, "sin ampliación"
    if r["quality"] < 0.10 or r["lost434"] > 0.15 or r["loss417"] > 0.5:
        return None, "tejido inestable"
    if tracking and not registration(r["track"]):
        return None, "registro discordante"
    if loss and (g["loss"] > 0.10 or g["error"] > 0.04):
        return None, "posible pérdida de contraste"
    if (
        min(g["cross"], g["end"], s["event"], r["net"]["cross"], r["new"]["cross"])
        < 0.90
        or g["gain"] < 0.85
        or r["gapEnd"] >= -2
    ):
        return None, "avance no confirmado"
    if g["late"] > 0.35 or s["boundary"] > 0.6 or r["gap8"] >= -1:
        return None, "frontera incierta"
    times = [g["point"], r["before435"], s["point"]]
    if max(times) - min(times) > 0.75 or not 6 <= median(times) < 7.75:
        return None, "relojes discordantes"
    t = median(times)
    return dict(side=-1, at=r["origin"] + 9.9, t=t), "ampliación con registro"
