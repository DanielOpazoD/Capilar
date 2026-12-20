"""Publicar datos y ejemplos sin incluir videos personales ni el banco completo."""

from campo96 import read, ROOT, CACHE
import shutil, json


def scenes(k, data):
    rows = read(ROOT / f"r{k}/Lecturas.json")
    hands = {}
    for r in rows:
        hands.setdefault(r["seed"], {})[r["slot"]] = r

    def hit(r, key):
        b = r[key]
        return int(
            bool(b)
            and r["T"] is not None
            and b["at"] >= r["start"] + r["T"] - 1e-7
            and abs(b["t90"] - r["T"]) < 0.5
        )

    def gain(h, m, n):
        return sum(hit(h[i], "event") - hit(h[i], "base") for i in (m, n))

    def difference(h, m, n):
        return sum(
            abs(
                (h[i]["event"] or {}).get("t90", 0) - (h[i]["base"] or {}).get("t90", 0)
            )
            for i in (m, n)
        )

    slow = [h for h in hands.values() if h[2]["T"] >= 6]
    positive = max(
        hands.values(),
        key=lambda h: (
            gain(h, 0, 6),
            sum(hit(h[i], "event") for i in [0, 6]),
            difference(h, 0, 6),
        ),
    )
    long = max(
        slow,
        key=lambda h: (
            gain(h, 2, 7),
            sum(hit(h[i], "event") for i in [2, 7]),
            difference(h, 2, 7),
        ),
    )
    trouble = min(slow, key=lambda h: (gain(h, 2, 7), -difference(h, 2, 7), -h[2]["T"]))
    best = max(
        (r for r in rows if r["T"] is None),
        key=lambda r: (
            r["key"] in data["newFPs"],
            bool(r["event"]),
            bool(r["base"]),
            r["slot"] == 9,
        ),
    )
    negative = hands[best["seed"]]
    ids = [best["slot"], 3 if best["slot"] != 3 else 9]
    result = []
    for j, (h, idx) in enumerate(
        [(positive, [0, 6]), (long, [2, 7]), (trouble, [2, 7]), (negative, ids)]
    ):
        pair = []
        for slot in idx:
            r = h[slot]
            path = f"r{k}/muestra{j}-{slot}.mp4"
            shutil.copyfile(
                CACHE / str(k) / r["arm"] / "clips" / (r["key"] + ".mp4"), ROOT / path
            )
            pair.append(
                dict(
                    file=path,
                    ref=r["T"],
                    zero=r["start"],
                    old=(r["base"] or {}).get("t90"),
                    new=(r["event"] or {}).get("t90"),
                    title=[
                        "Sin rebote",
                        "Detención rápida",
                        "Sin rebote",
                        "Detención lenta",
                        "Sin cambio",
                        "Sin cruce a 10 s",
                        "Con rebote",
                        "Con rebote",
                        "Con brillo",
                        "Cambio de luz",
                    ][slot],
                    glove=r["glove"],
                    mode=r["mode"],
                    seed=r["seed"],
                )
            )
        result.append(pair)
    return result


def generate():
    from casos96 import build

    data = []
    for k in range(96, 102):
        root = ROOT / f"r{k}"
        p = read(root / "Pares.json")
        meta = read(root / "Balance.json")
        metrics = {}
        for g in ["all", "slow", "fast", "long"]:
            q = p["global"][g]
            pairs = p["global"]["paired"]["total" if g == "all" else g]
            metrics[g] = {
                j: {
                    **{
                        f: q[j][f]
                        for f in (
                            "valid",
                            "crossings",
                            "hit",
                            "mae",
                            "precision",
                            "coverage",
                        )
                    },
                    "pair": pairs[j]["bothHit"],
                    "n": pairs[j]["n"],
                }
                for j in ("base", "event", "anchor", "origin")
            }
        data.append(
            dict(
                k=k,
                title=meta["title"],
                note=meta["note"],
                ok=p["pass"],
                metrics=metrics,
                new=len(p["newFPs"]),
                control=p["global"]["all"]["event"]["controls"],
                before=p["global"]["all"]["base"]["fp"],
                after=p["global"]["all"]["event"]["fp"],
                baseline=read(root / "Politica.json")["previous"] if k < 101 else 85,
                current=k if k < 101 else read(root / "Cierre.json")["champion"],
                scenes=scenes(k, p),
            )
        )
    data[-1]["common"] = read(ROOT / "r101/Comun.json")
    data[-1]["stress"] = read(ROOT / "r101/Reto.json")
    q = read(ROOT / "r101/Color.json")
    data[-1]["order"] = {}
    for k in map(str, range(96, 101)):
        raw = list(q["101"][k]["order"].values()) + list(
            q["estres"][k]["order"].values()
        )
        data[-1]["order"][k] = {
            name: dict(ordered=r["wins"], n=r["n"])
            for name, r in zip(
                ["short", "long", "glint", "tint", "clean", "light", "motion", "both"],
                raw,
            )
        }

    data[-1]["demos"] = build()
    (ROOT / "Panel.html").write_text(
        (ROOT / "plantilla.html")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ),
        )
    )


if __name__ == "__main__":
    generate()
