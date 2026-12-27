"""Repetir el lector completo en MP4 cambiados y una muestra fija."""

from concurrent.futures import ProcessPoolExecutor
from rutas222 import T, ROOT, read, write
from lector226 import analyze
from sello226 import verify


def repeat(r):
    matches = list((T / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(matches) == 1
    trial = analyze(matches[0])
    diffs = []
    for k in ("214", "220", "226"):
        assert bool(r[k]) == bool(trial[k]), (r["key"], k)
        if r[k]:
            diffs.append(abs(r[k]["t90"] - trial[k]["t90"]))
    delta = max(diffs, default=0.0)
    assert delta < 0.001
    return dict(key=r["key"], route=r["route226"], delta=delta)


if __name__ == "__main__":
    verify()
    sample = {}
    for name in ("173", "deriva", "estres"):
        rows = read(ROOT / ("N" + name + ".json"))
        for status in (True, False):
            for r in [v for v in rows if bool(v["226"]) == status][:3]:
                sample[r["key"]] = r
        for r in rows:
            if any(bool(r[k]) != bool(r["226"]) for k in ("214", "220")):
                sample[r["key"]] = r
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(repeat, sample.values()))
    print(len(out), max(r["delta"] for r in out))
    write(ROOT / "Relectura.json", out)
