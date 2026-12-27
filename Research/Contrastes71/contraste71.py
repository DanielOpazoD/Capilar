"""Comparación de las dos bandas en idénticas ventanas con el mismo profesor de cada experimento."""

from collections import defaultdict

import banco70
import numpy as np
from bandas70 import components, supervised
from bandas70 import intervals as bounds70
from capas66 import save
from politica70 import checked as rule70

from banco71 import HERE, TEST
from bandas71 import intervals, summarize
from lotes71 import archive, read, table
from politica71 import checked


def from70(name):
    predictions = read(archive("prev-" + name))
    for r, _, p, y in supervised(name):
        if p["signal"]:
            yield r, p["signal"], predictions[r["key"]], y


def from71(name):
    for r, _, p, y in table(name, with_truth=True):
        if p["trial"]:
            yield r, p["signal"], p["trial"], y


def measure(rows, c70, c71):
    data = defaultdict(list)
    for r, s, q, y in rows:
        for label, part in [("70", bounds70(components(s), c70)), ("71", intervals(summarize(q), c71))]:
            for k in ("g", "d", "t"):
                if y[k] is None:
                    continue
                b = part[k]
                data[label, k].append(
                    [r["seed"], y[k], b["center"], b["lo"] <= y[k] <= b["hi"], b["hi"] - b["lo"]]
                )
    report = {"70": {}, "71": {}}
    for (label, k), arr in data.items():
        seeds, truth, pred, covers, width = np.array(arr).T
        joint = [min(covers[seeds == s]) for s in np.unique(seeds)]
        slope = float(np.cov(truth, pred, ddof=0)[0, 1] / truth.var()) if truth.var() > 1.0e-9 else None
        report[label][k] = dict(
            films=len(arr),
            hands=len(joint),
            mae=float(abs(pred - truth).mean()),
            bias=float((pred - truth).mean()),
            width=float(width.mean()),
            covered=float(covers.mean()),
            joint=float(np.mean(joint)),
            slope=slope,
            predicted=float(pred.mean()),
            truth=float(truth.mean()),
        )
    return report


def main():
    old = rule70()["calibration"]
    new = checked()["calibration"]
    data = {}
    for n in banco70.TEST:
        data["prev-" + n] = list(from70(n))
    for n in TEST:
        data[n] = list(from71(n))
    data["total"] = data["examen"] + data["replica"]
    data["paradas"] = [v for v in data["total"] if v[0]["case"] == "parada"]
    data["frontera"] = [v for v in data["paradas"] if v[0]["ceiling"] <= 0.112]
    data["sinRebote"] = [v for v in data["total"] if v[0]["T"] and v[0]["mode"] != "rebote"]
    data["cruces"] = [v for v in data["total"] if v[0]["T"]]
    data["rebote"] = [v for v in data["total"] if v[0]["mode"] == "rebote"]
    for k in ("hasta800", "hasta875", "hasta895", "hasta899", "hasta910", "hasta950"):
        data[k] = [v for v in data["prev-escalera"] if v[0]["case"] == k]
    out = {k: measure(v, old, new) for k, v in data.items()}
    save(HERE / "Comparacion.json", out)
    for key in ("prev-escalera", "paradas", "sinRebote", "cruces"):
        print(
            key,
            [
                (kind, round(report["d"]["covered"], 4), round(report["d"]["mae"], 4))
                for kind, report in out[key].items()
            ],
        )


if __name__ == "__main__":
    main()
