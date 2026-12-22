"""Paridad entre procesamiento del MP4 y matrices precomputadas."""

from concurrent.futures import ProcessPoolExecutor
from rutas246 import T, ROOT, write
from lector250 import analyze
from sello250 import verify


def sample(rows):
    return [
        r
        for i, r in enumerate(rows)
        if i % 96 == 0
        or bool(r["244"]) != bool(r["250"])
        or (
            r["250"]
            and (
                r["T"] is None
                or abs(r["250"]["t90"] - r["T"]) >= 0.50
                or (r["244"] and abs(r["244"]["t90"] - r["T"]) >= 0.50)
            )
        )
    ]


def check(r):
    files = list((T / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(files) == 1
    a = analyze(files[0])
    dt = 0.0
    for k in ["244", "250"]:
        assert bool(r[k]) == bool(a.get(k)), (r["key"], k)
        if r[k]:
            dt = max(dt, abs(r[k]["t90"] - a[k]["t90"]))
    assert dt < 0.001, (r["key"], dt)
    return dict(key=r["key"], difference=dt)


if __name__ == "__main__":
    from comparar251 import groups

    verify()
    rows = sample(groups()[0])
    print("Relectura", len(rows), flush=True)
    with ProcessPoolExecutor(6) as pool:
        out = list(pool.map(check, rows))
    verify()
    write(ROOT / "Relectura.json", out)
    print(len(out), max(r["difference"] for r in out))
