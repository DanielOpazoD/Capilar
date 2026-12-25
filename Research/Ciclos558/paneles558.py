from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "build"
WORK = BASE / "ciclos558"
NEW = {"ensayo": (31101001, 40), "replica": (31102001, 40), "suave": (31103001, 24)}
BANK = {"desarrollo": (31104001, 40), **NEW}


def seeds(group):
    s, n = BANK[group]
    return range(s, s + n)
