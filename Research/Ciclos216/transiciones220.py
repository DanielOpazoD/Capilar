"""Exploración posterior. No hay referencias de retirada ni T90 en estos archivos."""

from collections import Counter
from entradas156 import available
from movimiento220 import localize
from prefijos219 import c
from rutas216 import ROOT, T, read, write
import numpy as np

if __name__ == "__main__":
    out = {}
    for file, src, key in available():
        cache = read(T / "compatibilidad" / (key + ".json"))
        if len(cache) != 3:
            continue
        t, x = c.atlas80.decode(file)
        why = cache[0]["reason"]
        counter = out.setdefault(why, Counter())
        counter["n"] += 1
        for k, clock, images in [
            ("original", t, x),
            ("reverse", t[-1] - t[::-1], x[::-1]),
            ("static", t, np.broadcast_to(x[:1], x.shape)),
        ]:
            candidate = localize(clock, images)
            counter[k] += int(bool(candidate))
            counter[k + "Supported"] += int(bool(candidate and candidate["supported"]))
        print(why, counter, flush=True)
    assert sum(v["n"] for v in out.values()) == 16
    write(ROOT / "Transiciones.json", out)
