from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "build"
WORK = BASE / "ciclos558"
NEW = {"ensayo": (31101001, 40), "replica": (31102001, 40), "suave": (31103001, 24)}
BANK = {"desarrollo": (31104001, 40), **NEW}


def seeds(group):
    s, n = BANK[group]
    return range(s, s + n)


# Ampliación de desarrollo tras observar la primera tanda en el ajuste histórico.
PLUS = {f"b{i}": (31105001 + 1000 * i, 64) for i in range(7)}
BANK.update(PLUS)
BLOCKS = {
    k: [s for j in idx for s in seeds(f"b{j}")]
    for k, idx in [("forma", range(5)), ("epoca", [5]), ("margen", [6])]
}
