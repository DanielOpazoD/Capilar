"""Unir resultados, contrastar cada mano consigo misma y preparar material reproducible sin imágenes reales."""

import csv
import json
from collections import Counter

import numpy as np

from bandas64 import HERE, OUT, ROOT, save
from pliegues64 import arms

SETS = ("ensayo64", "fino64", "trama64")


def load(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def paired(a, b):
    assert len(a) == len(b)
    overlap = []
    lost = gained = 0
    y = Counter()
    flips = Counter()
    for x, z in zip(a, b):
        assert (x["seed"], x["case"], x["T"], x["curve"]) == (
            z["seed"],
            z["case"],
            z["T"],
            z["curve"],
        )
        va = x["valid"] == "True"
        vb = z["valid"] == "True"
        if va and vb:
            overlap.append(abs(float(x["seconds"]) - float(z["seconds"])))
        lost += int(va and not vb)
        gained += int(vb and not va)
        q = int(z["hit"] == "True") - int(x["hit"] == "True")
        y[x["seed"]] += q
        flips["new"] += int(q > 0)
        flips["old"] += int(q < 0)
    d = np.asarray(overlap)
    bs = np.random.default_rng(6492).choice(list(y.values()), (10000, len(y))).mean(1) * 0.5
    return dict(
        hands=len(y),
        validBoth=len(d),
        deltaMedian=float(np.median(d)) if len(d) else None,
        deltaMax=float(d.max()) if len(d) else None,
        deltaOver=int((d >= 0.5).sum()),
        gained=gained,
        lost=lost,
        gainsHit=flips["new"],
        lossesHit=flips["old"],
        yieldDelta=float(np.mean(list(y.values())) * 0.5),
        yieldDiff95=np.quantile(bs, [0.025, 0.975]).tolist(),
    )


def get(name):
    clips = load(name)
    with (ROOT / f"{name}-lecturas.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(clips) == len(rows) == 960
    for r, c in zip(rows, clips):
        assert r["key"] == c["key"] and r["sha"] == c["sha"]
        r["crf"] = c["crf"]
        r["release"] = c["release"]
        r["inherited60"] = c["base"] is not None
    rec = {
        k: load(name + "-" + k)
        for k in ("motor", "bandas", "rastreo", "origen", "motivos", "detalle")
    }
    by = {k: [r for r in rows if r["arm"] == k] for k in arms(name)}
    assert len(set(r["sha"] for r in rows)) == 960
    rec["pairs"] = {k: paired(by["original"], by[k]) for k in arms(name)[1:]}
    if "textura" in by:
        rec["pairs"]["variable-textura"] = paired(by["variable"], by["textura"])
    rec["errors"] = [
        {
            k: r[k]
            for k in ("arm", "seed", "case", "kind", "condition", "glove", "seconds", "inherited60")
        }
        for r in rows
        if r["fp"] == "True"
    ]
    rec["gloves"] = sum(r["glove"] == "True" for r in rows[::12])
    rec["seeds"] = [min(int(r["seed"]) for r in rows), max(int(r["seed"]) for r in rows)]
    return rows, by, rec


def interaction(blocks):
    # Mismos casos medibles en las cuatro variantes para no mezclar cambios de cobertura y de tiempo.
    columns = [blocks[n][k] for n in ("ensayo64", "fino64") for k in ("original", "variable")]
    diffs = []
    for group in zip(*columns):
        assert len({(r["seed"], r["case"], r["curve"]) for r in group}) == 1
        if not all(r["valid"] == "True" for r in group):
            continue
        a, b, c, d = (float(r["seconds"]) for r in group)
        diffs.append([abs(b - a), abs(d - c), abs(c - a), abs(d - b)])
    assert diffs
    m = np.array(diffs)
    return dict(
        n=len(diffs),
        paired={
            k: dict(median=float(np.median(a)), over=int((a >= 0.5).sum()))
            for k, a in zip(("foldsA", "foldsB", "codecOriginal", "codecVariable"), m.T)
        },
    )


def compile_all():
    OUT.mkdir(parents=True, exist_ok=True)
    records = {}
    blocks = {}
    items = []
    for name in SETS:
        rows, blocks[name], records[name] = get(name)
        items.extend(dict(banco=name, **r) for r in rows)
    assert len(set(r["seed"] for r in items)) == 160
    for k in arms("ensayo64"):
        assert [r["key"] for r in blocks["ensayo64"][k]] == [r["key"] for r in blocks["fino64"][k]]
    records["codec"] = {
        k: paired(blocks["ensayo64"][k], blocks["fino64"][k]) for k in arms("ensayo64")
    }
    records["interaction"] = interaction(blocks)
    records["overall"] = dict(
        mp4=len(items),
        hands=len({r["seed"] for r in items}),
        controlTotal=sum(not r["T"] for r in items),
        falsePositive=sum(r["fp"] == "True" for r in items),
        falseHands=len({r["seed"] for r in items if r["fp"] == "True"}),
        inherited=sum(r["fp"] == "True" and r["inherited60"] for r in items),
        stalled=sum(r["case"] == "detenido" and r["fp"] == "True" for r in items),
    )
    save(OUT / "Resultados.json", records)
    (HERE / "Resultados.json").write_bytes((OUT / "Resultados.json").read_bytes())
    with (OUT / "Lecturas.csv").open("w", encoding="utf-8-sig", newline="") as f:
        c = csv.DictWriter(f, list(items[0]))
        c.writeheader()
        c.writerows(items)
    print("MP4", len(items), "FP", sum(r["fp"] == "True" for r in items))
    for k in SETS:
        data = records[k]
        print(k, "FP", data["errors"])
        for a, b in data["motor"]["summary"].items():
            r = b["total"]
            s = data["bandas"][a]
            o = data["origen"][a]
            print(
                a,
                s["n"],
                s["18"].get("near", "-"),
                o["pulpejo"][0]["correct"],
                r["valid"],
                r["hit"],
                r["fp"],
                r["mae"],
            )
    print("codec", records["codec"])


if __name__ == "__main__":
    compile_all()
