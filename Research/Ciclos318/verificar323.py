"""Comprobar decisiones a partir de señales exportadas, sin etiquetas, en el repositorio completo."""

import csv
from collections import Counter

from informe323 import CSV, DIAG, parse
from regla322 import decide
from sello322 import verify


def replay():
    verify()
    counts = Counter()
    with CSV.open() as f:
        for row in csv.DictReader(f):
            r = parse(row)
            obs = {k: r[k] for k in DIAG + ["status"]} if r["date"] is not None else {}
            event, reason = decide({k: r[k] for k in ("244", "310", "316")}, obs)
            assert bool(event) == bool(r["322"])
            if event:
                assert all(abs(event[k] - r["322"][k]) < 1e-6 for k in event)
            if reason != r["route"]:
                assert (
                    r["route"] == "sin registro"
                    and not event
                    and reason == "sin propuesta"
                )
            counts[r["route"]] += 1
    verify()
    assert sum(counts.values()) == 48096
    print(sum(counts.values()), counts)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    replay()
