"""Lectura intacta de 63. Extraer únicamente el instante de emisión y la cifra comunicada."""

import sys

import numpy as np
from leer65 import decode_bank, score, stats

from capas66 import ROOT, save


def run(name):
    from unittest.mock import patch

    import leer65

    with patch.object(leer65, "ROOT", ROOT):
        source, events, *_ = decode_bank(name)
    summary = []
    for r, e in zip(source, events, strict=True):
        if e is not None:
            assert np.isfinite([e[k] for k in ("t90", "at", "onset")]).all()
            assert e["at"] >= e["onset"] and e["t90"] > 0
        summary.append(
            dict(
                key=r["key"],
                event=None if e is None else {k: float(e[k]) for k in ("at", "onset", "t90")},
            )
        )
    save(ROOT / f"{name}-base.json", summary)
    groups = [(r, score(r, e)) for r, e in zip(source, events)]
    print(name, stats(groups))
    for cls in ("rapido", "medio", "lento", "nulo", "detenido", "contacto"):
        print(
            cls,
            {
                k: v
                for k, v in stats([(r, s) for r, s in groups if r["case"] == cls]).items()
                if k in ("hit", "valid", "fp", "early")
            },
        )


if __name__ == "__main__":
    run(sys.argv[1])
