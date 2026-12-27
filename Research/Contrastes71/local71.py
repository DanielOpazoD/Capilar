"""Lector para reproducir los dispositivos y el tamaño de entrada de los extractores de 67 y 68."""

import inferir67
import inferir68
from torch import nn

from lector71 import Lector71


class Extractor(nn.Module):
    """Igualar la forma de los tensores sin utilizar observaciones de otras manos ni otras películas."""

    def __init__(self, net):
        super().__init__()
        self.net = net

    def forward(self, *args):
        if any(len(x) != 1 for x in args):
            raise ValueError("Se requiere una sola película")
        copies = [x.expand(6, *x.shape[1:]).contiguous() for x in args]
        return tuple(y[:1] for y in self.net(*copies))


class LectorLocal71(Lector71):
    def __init__(self):
        # Los modelos 69, 70 y 71 y las reglas permanecen en la CPU.
        super().__init__(device="cpu")
        self.tracker = [Extractor(inferir67.load(i)).eval() for i in range(3)]
        self.optics = [Extractor(net).eval() for net in inferir68.load()]
