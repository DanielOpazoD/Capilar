"""Congela lector, comparación, admisión e integridad de los cuatro grupos de redes."""

import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def stamp():
    names = (
        "Plan.md Decision.md Politica.json Entrenamiento.json selector.npz entorno.sh "
        "red83.py entrenar83.py banco83.py capturar83.py datos83.py inferir83.py "
        "rasgos83.py politica83.py lector83.py sellar83.py evaluar83.py "
        "simulador/peliculas83.py simulador/desafio83.py simulador/latente83.py simulador/referencia83.py "
        "externo/Huellas.json externo/evaluar.py replica83.py simulador/lentos83.py auditoria/pares82.py auditoria/revisar.py ../Invariancia82/replica/correccion.py"
    ).split()
    names += ["pesos/color%d.npz" % i for i in range(12)]
    return {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in names}


def verify():
    from sellar82 import verify as prior

    prior()
    if stamp() != json.loads((HERE / "Sello.json").read_text()):
        raise ValueError("Lector o protocolo 83 modificado")


if __name__ == "__main__":
    from sellar82 import verify as prior

    prior()
    with (HERE / "Sello.json").open("x") as f:
        json.dump(stamp(), f, indent=1)
    verify()
