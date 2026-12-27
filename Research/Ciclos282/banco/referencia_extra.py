"""Rehacer las referencias del banco confirmatorio con el simulador congelado."""

import referencia as ref
from prefijos import wait_for

from generar_extra import ROOT, g

if __name__ == "__main__":
    ref.W = ROOT
    ref.ARMS = {"estres": {"reto": g.SEEDS}}
    wait_for(lambda: (ROOT / "estres/ready.json").is_file())
    ref.luz.src.sim.pool_init()
    ref.create("estres")
