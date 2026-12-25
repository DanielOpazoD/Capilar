"""Dos réplicas adicionales independientes con el simulador de 558 sin alterar el examen anterior."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from paneles558 import BANK

BANK.update(dict(rA=(31112001,48),rB=(31113001,48)))
from banco558 import WORK,bank,design,SEEDS  # noqa: E402,F401

if __name__=='__main__':
    if sys.argv[1]=='render':
        bank.main()
    elif sys.argv[1]=='masks':
        from propiedad555 import reference
        (WORK/'masks').mkdir(exist_ok=True)
        with ProcessPoolExecutor(int(os.getenv('MASKS','3')),initializer=bank.renderer) as pool:
            for s in pool.map(reference,SEEDS):
                print(s,flush=True)
