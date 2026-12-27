"""Nuevas familias después del fallo de compensación óptica. Grupo de reserva independiente."""

import sys

from generar612 import WORK, preparar, simular, swift

CONFIRM = {
    "centralR": (6500000, 1536, "general"),
    "luzR": (6503000, 2048, "otrasLuces"),
    "parR": (6506000, 384, "copias"),
    "swiftR": (66000, 64, "swift"),
}


def render(k):
    start, n, kind = CONFIRM[k]
    if not (WORK / (k + ".json")).exists():
        if kind == "swift":
            swift(k, start, n)
        else:
            simular(k, start, n, kind, workers=4)
    if not (WORK / (k + "_607.npz")).exists():
        preparar(k, workers=4)


if __name__ == "__main__":
    for key in sys.argv[1:] or CONFIRM:
        render(key)
