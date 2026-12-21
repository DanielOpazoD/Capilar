"""Compatibilidad de retirada en fuentes de desarrollo y lectura local optativa."""

from anatomia228 import describe, choose
from anatomia222 import c, cv, np
from prueba222 import camera
from transferencia226 import frames, recode, small
from rutas228 import ROOT, write
from sello228 import verify
import sys
from pathlib import Path


def probe(t, x):
    d = describe(t, x)
    k = choose(d)
    return dict(
        t=d["t"],
        old=d["old"],
        choice=k,
        center=d[k]["center"] if k else None,
        inverse=bool(choose(describe(t[-1] - t[::-1], x[::-1]))),
        pan=bool(choose(describe(t, camera(x)))),
    )


def personal(path):
    t, x = c.atlas80.decode(path)
    print("diagnóstico interno", describe(t, x), flush=True)
    a = frames(path, t)
    return {
        k: probe(t, v)
        for k, v in [
            ("original", x),
            ("small", small(a)),
            ("crf17", recode(a, 17)),
            ("crf35", recode(a, 35)),
        ]
    }


def public():
    from entradas156 import available

    counts = dict(n=0, format=0, decode=0, eligible=0, old=0, marks=0, inverse=0, pan=0)
    for path, _, _ in available():
        counts["n"] += 1
        try:
            t, x = c.atlas80.decode(path)
        except ValueError as e:
            counts["format" if "vertical" in str(e) else "decode"] += 1
            continue
        counts["eligible"] += 1
        z = probe(t, x)
        for k in ("old", "inverse", "pan"):
            counts[k] += int(z[k])
        counts["marks"] += int(bool(z["choice"]))
    return counts


if __name__ == "__main__":
    verify()
    cv.setNumThreads(1)
    if len(sys.argv) == 2:
        print(personal(Path(sys.argv[1])))
    else:
        z = public()
        print(z)
        write(ROOT / "Publicos.json", z)
