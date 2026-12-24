"""Revisión posterior al examen primario. Evaluar separadamente en la extensión."""

from politica472 import reader


def revised(row):
    # Esta ruta solo conserva o retira las emisiones de 466S.
    safe, reason = reader(row, expand=False)
    if row.get("466S") or not row["valid"]:
        return safe, reason
    # La región y su red pueden compartir una ilusión. Exigir la trayectoria histórica.
    candidate, _ = reader(row, boundary=False)
    if not candidate:
        return None, reason
    h, s, u = row["deep"], row["spatial"], row["regional"]
    if min(h["cross"], row["gpu"]["cross"]) < 0.75 or abs(h["point"] - u["time"]) > 1.0:
        return None, "sin confirmación temporal externa a la malla"
    if sum(v >= 0.5 for v in (s["late"], s["lightLate"], h["late"])) >= 2:
        return None, "mayoría prolongada"
    t = 0.50 * h["point"] + 0.25 * u["time"] + 0.25 * s["point"]
    if not 0 < t < 8:
        return None, "límite de cifra"
    return dict(side=-1, t=t, at=candidate["at"]), "nuevo por tres relojes"
