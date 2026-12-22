"""Verificar el procesamiento por lotes repitiendo archivos completos desde sus MP4."""

from concurrent.futures import ProcessPoolExecutor
from rutas240 import ROOT, T, read, write
from lector244 import analyze
from sello244 import verify


def check(r):
    paths = list((T / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(paths) == 1
    trial = analyze(paths[0])
    delta = 0.0
    for k in ["244", "acuerdo", "238", "sinAjuste"]:
        assert bool(trial.get(k)) == bool(r[k]), (k, r["key"])
        if r[k]:
            delta = max(delta, abs(trial[k]["t90"] - r[k]["t90"]))
    assert delta < 0.001, (r["key"], delta)
    return dict(key=r["key"], difference=delta)


def sample(rows):
    return [
        r
        for i, r in enumerate(rows)
        if i % 120 == 0
        or any(bool(r[k]) != bool(r["244"]) for k in ["232", "acuerdo", "238"])
        or (r["244"] and (r["T"] is None or abs(r["244"]["t90"] - r["T"]) >= 0.5))
    ]


if __name__ == "__main__":
    from comparar245 import sets

    verify()
    rows = sample(sets()[0])
    print("Muestra", len(rows), flush=True)
    with ProcessPoolExecutor(5) as pool:
        out = list(pool.map(check, rows))
    verify()
    print(len(out), max(z["difference"] for z in out))
    write(ROOT / "Relectura.json", out)
