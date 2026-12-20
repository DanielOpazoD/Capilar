"""Contraste por igualdad exacta de matrices del sensor, sin leer dictámenes."""

import argparse
from time import sleep

from generar import ROOT, HERE, base
from perfiles144 import collect, historical


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    opt = parser.parse_args()
    earlier = set()
    n_before = 0
    recent = [ROOT.parents[1] / name for name in ("149", "deriva", "estres")]
    for directory in [*historical(), *recent]:
        n, data = collect(directory)
        n_before += n
        earlier.update(data)
    print("Anteriores", n_before, len(earlier), flush=True)
    while opt.wait and not (ROOT / "ready.json").is_file():
        sleep(3)
    assert (ROOT / "ready.json").is_file()
    n, data = collect(ROOT)
    assert earlier.isdisjoint(data)
    summary = dict(previousProfiles=n_before, previousDistinct=len(earlier),
                   profiles=n, distinct=len(data), equalToHistorical=0)
    base.atomic(HERE / "Observaciones.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
