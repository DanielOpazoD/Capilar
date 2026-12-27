"""Repetir tomas individuales por contenido y sin información del banco."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from simulador338 import CLIPS, B


def single(meta):
    from extraer314 import init
    from lector334r import analyze

    init()
    path = CLIPS / (meta["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == meta["sha"]
    return {"key": meta["key"], **analyze(path)}


def readings():
    from base339 import verify

    verify()
    rows = json.loads((B / "manifiesto.json").read_text())
    # Una activa y una detenida de cada banda y familia, en manos distintas, más nula y RGB.
    chosen = []
    for i in range(5):
        for j, f in enumerate(("origen", "hill")):
            for c in (True, False):
                eligible = [
                    r
                    for r in rows
                    if r["band"] == i
                    and r["family"] == f
                    and r["contrast"] == 1
                    and r["camera"] == "perfil"
                    and bool(r["T"]) == c
                ]
                chosen.append(eligible[i + 2 * j + int(c)])
    chosen.extend(
        [
            next(r for r in rows if r["camera"] == "rgb"),
            next(r for r in rows if r["family"] == "nula"),
        ]
    )
    with ProcessPoolExecutor(2) as pool:
        data = list(pool.map(single, chosen))
    (B / "unicas.json").write_text(json.dumps(data, allow_nan=False))
    verify()


def compare():
    by_key = {r["key"]: r for r in json.loads((B / "predicciones.json").read_text())}
    single = json.loads((B / "unicas.json").read_text())
    assert len(single) == len({r["key"] for r in single}) == 22

    def distance(x, y):
        assert bool(x) == bool(y)
        if not x:
            return 0
        return max(
            abs(x[k] - y[k]) for k in ("onset", "t90", "at", "lo", "hi") if k in x
        )

    out = []
    for s in single:
        r = by_key[s["key"]]
        assert r["side334R"] == s["side"]
        diff = max(distance(s[k], r[k]) for k in ("244", "316"))
        diff = max(diff, distance(s["334"], r["334R"]))
        assert diff < 0.001, (r["key"], diff)
        out.append({"key": s["key"], "read": bool(s["334"]), "maxDifference": diff})
    return out


if __name__ == "__main__":
    readings()
