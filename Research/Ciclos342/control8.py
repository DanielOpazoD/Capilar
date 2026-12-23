"""Regla de sensibilidad de laboratorio, definida tras la primera evaluación."""


def protect(original, revised):
    if (original is None) != (revised is None):
        raise ValueError("La corrección cambió la admisión")
    if original is None:
        return None
    if original["at"] != revised["at"]:
        raise ValueError("Cambió la marca de auditoría")
    return revised if original["side"] == revised["side"] != 0 else original
