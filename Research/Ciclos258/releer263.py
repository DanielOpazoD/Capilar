"""Paridad de las matrices con la ruta completa de video, incluidos cambios y errores."""

from concurrent.futures import ProcessPoolExecutor
from rutas258 import T, ROOT, write
from lector262 import analyze
from sello262 import verify


def sample(rows, extra):
    for i, r in enumerate(rows):
        if (
            i % 96 == 0
            or bool(r["244"]) != bool(r["262"])
            or bool(r["256"]) != bool(r["262"])
            or (
                r["262"]
                and (
                    r["T"] is None
                    or abs(r["262"]["t90"] - r["T"]) >= 0.5
                    or (r["244"] and abs(r["244"]["t90"] - r["T"]) >= 0.5)
                )
            )
        ):
            yield r, extra


def check(pair):
    r, extra = pair
    home = T / "confirmacion" if extra else T
    paths = list((home / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(paths) == 1
    a = analyze(paths[0])
    dt = 0.0
    for k in ["244", "256", "262"]:
        assert bool(r[k]) == bool(a.get(k)), (r["key"], k)
        if r[k]:
            dt = max(dt, abs(r[k]["t90"] - a[k]["t90"]))
    assert dt < 0.001, (r["key"], dt)
    return dict(key=r["key"], difference=dt, confirm=extra)


if __name__ == "__main__":
    from comparar263 import groups

    verify()
    main, extra, _, _ = groups()
    rows = list(sample(main, False)) + list(sample(extra, True))
    print("Relectura", len(rows), flush=True)
    with ProcessPoolExecutor(3) as pool:
        out = list(pool.map(check, rows))
    verify()
    write(ROOT / "Relectura.json", out)
    print(len(out), max(r["difference"] for r in out))
