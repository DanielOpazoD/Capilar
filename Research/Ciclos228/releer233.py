"""Repetir el lector completo en MP4 cambiados y una muestra fija."""

from concurrent.futures import ProcessPoolExecutor
from rutas228 import T, ROOT, read, write
from lector232 import analyze
from sello232 import verify


def repeat(r):
    matches = list((T / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(matches) == 1
    trial = analyze(matches[0])
    diffs = []
    for k in ("220", "226", "232"):
        assert bool(r[k]) == bool(trial[k]), (r["key"], k)
        if r[k]:
            diffs.append(abs(r[k]["t90"] - trial[k]["t90"]))
    delta = max(diffs, default=0.0)
    assert delta < 0.001
    return dict(key=r["key"], route=r["route232"], delta=delta)


if __name__ == "__main__":
    verify()
    sample = {}
    for name in ("173", "deriva", "estres"):
        rows = read(ROOT / ("N" + name + ".json"))
        for status in (True, False):
            for r in [v for v in rows if bool(v["232"]) == status][:3]:
                sample[r["key"]] = r
        for r in rows:
            if (
                r["232"] and (r["T"] is None or abs(r["232"]["t90"] - r["T"]) >= 0.5)
            ) or any(bool(r[k]) != bool(r["232"]) for k in ("220", "226")):
                sample[r["key"]] = r
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(repeat, sample.values()))
    print(len(out), max(r["delta"] for r in out))
    write(ROOT / "Relectura.json", out)
