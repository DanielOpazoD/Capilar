"""Repetir el mismo lector sellado y remuestrear por cámara en la réplica."""

import torch
from sellar83 import verify
from datos83 import clips
from lector83 import measure
from inferir83 import load
from evaluar83 import save, table
from recontar83 import analyze

if __name__ == "__main__":
    verify()
    torch.set_num_threads(3)
    rr, x, v = clips({"lentos83": range(3740001, 3740097)})
    measure(rr, x, v, load())
    save("Lentos", rr)
    table(rr, "Lentos")
    save("Replica", analyze(rr))
