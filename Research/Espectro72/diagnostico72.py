"""Probar el acceso a los lectores manteniendo todas las decisiones cerradas."""

from collections import Counter

import numpy as np
from capas66 import save
from politica70 import profile

from banco72 import HERE, ROOT, TEST
from embudo72 import first
from gemelos72 import WORK
from lotes72 import read


def examine(directory):
    totals = {k: Counter() for k in ("positive", "control")}
    for name in TEST:
        bank = read(directory / (name + ".json"))
        preds = read(directory / (name + "-lectores.json"))
        for r, p in zip(bank, preds, strict=True):
            assert r["key"] == p["key"]
            v, s = p["reference"], p["signal"]
            group = totals["positive" if r["T"] else "control"]
            group["all"] += 1
            why = first(v, s)
            if why is None:
                group["open"] += 1
            if why != "contraste frente al ruido":
                continue
            group["lowSNR"] += 1
            a = profile(v, s)
            if min(a["old"], a["t"]) <= 5:
                group["alsoTime"] += 1
                continue
            if a["value"] <= -1:
                group["alsoPrior"] += 1
                continue
            group["onlySNR"] += 1
            item = s["sample"]
            peak = np.array(item["first"])
            z = np.minimum(peak, peak - np.array(item["end"])) / np.maximum(0.5, item["noise"])
            assert abs(z[0] - a["snr"]) < 1.0e-6
            count = int((z[1:] > 2.5).sum())
            group["alternate" + str(count)] += 1
            if count >= 2:
                group["majority"] += 1
            if z[2] > 2.5:
                group["shaft"] += 1
            if z[3] > 2.5:
                group["restored"] += 1
    return totals


def main():
    twins = read(WORK / "datos.json")
    changes = {}
    for i, j in [("a", "b"), ("b", "a")]:
        changes[i] = dict(Counter(v[j]["reason"] for v in twins if v[i]["entry"] and not v[j]["entry"]))
    out = dict(twins=changes, first=examine(ROOT), independent=examine(ROOT / "confirmacion"))
    save(HERE / "Acceso.json", out)
    print(out)


if __name__ == "__main__":
    main()
