"""Paridad de las matrices con la ruta completa de video, incluidos cambios y errores."""

from concurrent.futures import ProcessPoolExecutor
from rutas282 import T, ROOT, write
from lector286 import analyze
from sello286 import verify


def sample(rows, extra):
    for i, r in enumerate(rows):
        if (
            i % 96 == 0
            or bool(r["244"]) != bool(r["286"])
            or any(
                bool(r[k]) != bool(r["286"])
                for k in ["256", "262", "264", "268", "274", "280"]
            )
            or (
                r["286"]
                and (
                    r["T"] is None
                    or abs(r["286"]["t90"] - r["T"]) >= 0.5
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
    for k in ["244", "256", "262", "264", "268", "274", "280", "286"]:
        assert bool(r[k]) == bool(a.get(k)), (r["key"], k)
        if r[k]:
            dt = max(dt, abs(r[k]["t90"] - a[k]["t90"]))
    if r["286"]:
        for name in ["lo", "hi"]:
            assert abs(a["286"][name] - r["286"][name]) < 0.001
    assert dt < 0.001, (r["key"], dt)
    return dict(key=r["key"], difference=dt, confirm=extra)


if __name__ == "__main__":
    from metricas287 import read

    verify()
    root = ROOT / "lecturas"
    main = sum(
        [read(root / ("P" + k + ".json")) for k in ("173", "deriva", "estres")], []
    )
    extra = read(root / "Restres.json")
    rows = list(sample(main, False)) + list(sample(extra, True))
    print("Relectura", len(rows), flush=True)
    with ProcessPoolExecutor(3) as pool:
        out = list(pool.map(check, rows))
    verify()
    write(ROOT / "Relectura.json", out)
    print(len(out), max(r["difference"] for r in out))
