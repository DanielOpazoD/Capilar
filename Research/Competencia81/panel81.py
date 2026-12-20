"""Dos pares seleccionados después del análisis para visualizar el pronóstico."""

import csv
import json
import shutil

import numpy as np
import torch

from banco81 import HERE, HOME, compact
from inferir81 import load
from red81 import optical
from sellar81 import verify


def example(a, base, reader, name):
    key = a["key"]
    g = a["group"]
    with np.load(HOME / "raw" / (key + ".npz")) as f:
        x = torch.tensor(compact(f["x"][None]), dtype=torch.float32)
        start = float(f["start"])
    with torch.inference_mode():
        observed = optical(x)[0][0, :, :, 0].numpy()
        pred = torch.stack([net(x)[4][0, :, :, 0] for net in reader]).mean(0).numpy()
    shutil.copyfile(HOME / g / "clips" / (key + ".mp4"), HERE / (name + ".mp4"))
    return dict(
        key=key,
        file=name + ".mp4",
        start=start,
        truth=base[key]["T"],
        onset=base[key]["start"],
        out=float(a["81_seconds"]) if a["81_seconds"] else None,
        why=a["reason"],
        curve=observed.round(3).astype(float).round(3).tolist(),
        forecast=pred.astype(float).round(3).tolist(),
    )


def main():
    verify()
    torch.set_num_threads(1)
    nets = load()[6:]
    rows = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    data = json.loads((HERE / "Resultados.json").read_text())
    group = "prueba"
    base = {r["key"]: r for r in json.loads((HOME / (group + ".json")).read_text())}
    target = [r for r in rows if r["group"] == group]
    pairs = [
        (target[i], target[i + 1])
        for i in range(0, len(target), 2)
        if i % 6 < 4 and target[i]["candidate"] and target[i + 1]["candidate"]
    ]

    def order(pair):
        a, b = pair
        return (
            bool(b["81_seconds"]),
            a["81_hit"] == "True",
            a["reason"] == "nueva",
            abs(float(a["advantage"]) - float(b["advantage"])),
        )

    items = []
    for i in range(2):
        a, b = max((p for p in pairs if (float(p[0]["T"]) >= 6) == i), key=order)
        second = base[b["key"]]
        items.append(
            dict(
                fork=second["fork"] / second["fps"],
                clips=[
                    example(s, base, nets, "Par%d%s" % (i + 1, l))
                    for s, l in zip([a, b], ["A", "B"])
                ],
            )
        )
    payload = json.dumps(
        dict(items=items, summary=data, twins=json.loads((HERE / "diagnostico/Pareado.json").read_text())),
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    template = (HERE / "plantilla.html").read_text()
    (HERE / "Panel.html").write_text(template.replace("__DATA__", payload))
    print([(c["key"], c["truth"], c["out"]) for item in items for c in item["clips"]])


if __name__ == "__main__":
    main()
