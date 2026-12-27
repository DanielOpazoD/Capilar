"""Variante con confirmación cromática. Conserva el resultado anterior en el modo de servicio."""

from confirmar69 import guard, proposal
from lector69 import Lector69


class LectorB69(Lector69):
    def __init__(self, device="cpu"):
        guard()
        super().__init__(device)
        self.enabled = False

    def observar(self, t, x, *, touch=None, hz=30):
        data = super().observar(t, x, touch=touch, hz=hz)
        if "vote" in data:
            data["event"], data["reason"] = proposal(data["vote"], self.rule)
        return data
