"""Prueba independiente del archivo de video al resultado, incluidos controles idénticos."""

from datos174 import ROOT, W, read, write
from lector178 import analyze, display
from concurrent.futures import ProcessPoolExecutor


def replay(r):
    video = list((W / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    if len(video) != 1:
        raise ValueError(r["key"])
    result = analyze(video[0])
    y = result["event"]
    assert bool(y) == bool(r["178"]), (r["key"], result["reason"], r["reason"])
    diff = abs(y["t90"] - r["178"]["t90"]) if y else 0
    assert diff < 0.001
    return dict(key=r["key"], difference=diff, visible=display(result))


if __name__ == "__main__":
    rows = read(ROOT / "Lecturas.json")
    selected = {
        r["key"]: r for r in rows if r["seed"] == 8600049 and r["slot"] in (0, 1)
    }
    for bank in ("173", "deriva", "estres"):
        for positive in (True, False):
            for r in [
                v for v in rows if v["bank"] == bank and bool(v["178"]) == positive
            ][:4]:
                selected[r["key"]] = r
    for reason in ("apoyo adicional", "sin seguimiento", "geometría"):
        for r in [v for v in rows if v["reason"] == reason][:2]:
            selected[r["key"]] = r
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(replay, selected.values()))
    write(ROOT / "Relectura.json", out)
    print("Coinciden", len(out), "máximo", max(v["difference"] for v in out))
