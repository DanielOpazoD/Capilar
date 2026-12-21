"""Diagnósticos posteriores al examen 233. No se recalibra ningún modelo."""

from comparar233 import series, ROOT, read, compare
from pathlib import Path
import json


def metadata(home, r):
    folder = home / "banco" / r["bank"]
    p = list(folder.glob("*/" + str(r["seed"]) + ".json"))
    p = [path for path in p if path.parent.name != "audit"]
    assert len(p) == 1, p
    z = next(v for v in read(p[0]) if v["key"] == r["key"])
    return {
        k: z.get(k)
        for k in (
            "condition",
            "law",
            "ceiling",
            "glove",
            "fingers",
            "case",
            "mode",
            "crf",
        )
    }


def historical(name, rows):
    from rutas228 import BUILD, A
    from lector232 import analyze

    base = BUILD / f"ciclos{int(name[:3]) - 5}"
    for r in rows:
        if not r["226"] or r["220"]:
            continue
        home = (
            A / "contraste"
            if name == "185"
            else base / name[3:]
            if name[3:]
            else base / "banco" / r["bank"]
        )
        paths = list(home.glob("*/clips/" + r["key"] + ".mp4"))
        assert len(paths) == 1, (home, r["key"])
        trial = analyze(paths[0])
        assert trial["226"] and not trial["220"]
        yield dict(series=name, key=r["key"], raw=trial["checks232"][0])


if __name__ == "__main__":
    from rutas228 import T, BUILD

    rows, h, full = series()
    out = {r["key"]: metadata(T, r) for r in rows}
    for name, group in h.items():
        for r in group:
            if compare(r, "232")[1] or compare(r, "226")[1]:
                print(name, r["key"], r.get("limit"), r["bank"], flush=True)
                if not name[3:] and name != "185":
                    out[r["key"]] = metadata(BUILD / f"ciclos{int(name) - 5}", r)
    vals = [v for k, g in h.items() for v in historical(k, g)]
    for name, v in (("Etiquetas", out), ("OpticaAnterior", vals)):
        (ROOT / (name + ".json")).write_text(
            json.dumps(v, indent=1, allow_nan=False) + "\n"
        )
