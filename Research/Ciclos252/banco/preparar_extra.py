"""Crear el grupo confirmatorio y su previo en una ruta independiente."""

from collections import Counter
from unittest.mock import patch

import preparar as old

from generar_extra import HOME, ROOT, g


def seal(k):
    assert k == "estres" and old.W == ROOT
    folder = ROOT / k
    old.wait_for(lambda: len(list((folder / "audit").glob("*.json"))) == 48)
    rows = [r for seed in g.SEEDS for r in old.read(folder / "reto" / f"{seed}.json")]
    assert len(rows) == 384 and len(list((folder / "raw").glob("*.npz"))) == 384
    design = Counter(
        (r["camera81"], r["tissue81"] > 1, int(2 * (r["T"] - 6))) for r in rows[::8]
    )
    assert len(design) == 16 and set(design.values()) == {3}
    assert all(6 <= r["T"] < 8 for r in rows[::8])
    output = folder / "reto.json"
    old.write(output, rows)
    old.write(
        folder / "ready.json",
        {"videos": 384, "hands": 48, "sha256": {"reto.json": old.digest(output)}},
    )


def main():
    assert __debug__ and ROOT == HOME / "banco"
    old.W = ROOT
    old.ARMS = {"estres": {"reto": g.SEEDS}}
    old.one_thread()
    with patch.object(old, "seal", seal):
        old.prepare("estres")
    import previo239 as p

    p.W = HOME
    p.prepare("estres")
    import verificar_previos as check

    check.ROOT = HOME
    check.PREVIOUS = HOME.parents[1] / "ciclos246"
    result = check.check("estres")
    assert result["clips"] == 384
    old.write(HOME / "Previos.json", {"estres": result})
    print("Previo confirmatorio validado", result, flush=True)


if __name__ == "__main__":
    main()
