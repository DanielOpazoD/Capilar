"""Componentes fuera de campaña de la política 264. En inferencia se usan los pesos congelados."""

from rutas264 import LAST, PRIOR, read, write, ROOT, DEV, BUILD
from regla262 import decide
from regla256 import decide as previous
from riesgo261 import load
from calibrar262 import counts
import numpy as np


def dev():
    a, d = load(False)
    # Predicciones históricas de cada capa al excluir una campaña.
    q = np.load(LAST / "riesgo.npy")
    ok, date, *_ = decide(a, d, q, read(PRIOR / "Regla262.json"))
    base = BUILD / "ciclos252"
    old, _, *_ = previous(
        a,
        np.load(base / "oof254.npy"),
        **dict(np.load(base / "gpu.npz")),
        rule=read(PRIOR.parent / "Ciclos252/Regla256.json"),
    )
    a.update(proposed=date, agree=ok & old, from262=ok, from256=old)
    return a, d, q


if __name__ == "__main__":
    a, d, q = dev()
    y = a["target"]
    results = {}
    for k, m, t in [
        ("244", a["admitted"], a["t"]),
        ("262", a["from262"], a["proposed"]),
        ("264", a["agree"], a["proposed"]),
    ]:
        slow = (y >= 6) & (y < 8)
        results[k] = dict(
            total=counts(m, t, y, np.ones(len(y), bool)),
            slow=counts(m, t, y, slow),
            new=counts(m & ~a["admitted"], t, y, slow),
            folds={str(j): counts(m, t, y, slow & (a["g"] == j)) for j in DEV},
        )
        print(k, results[k]["total"], results[k]["slow"])
    write(ROOT / "Desarrollo264.json", results)
