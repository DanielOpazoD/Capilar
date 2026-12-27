"""Verificar la decisión por toma en CPU y la estabilidad al variar la captura."""

import csv
import json

import torch

import banco636
from banco630 import CAMERAS, WORK
from individual635 import check
from lector636 import predict
from seguimiento635 import describe


def run():
    torch.set_num_threads(1)
    banco636.register()
    winner = json.loads((WORK / "Decision636.json").read_text())["lector"]
    with (WORK / "Predicciones636.csv").open() as f:
        records = list(csv.DictReader(f))
    data = {k: [r for r in records if r["condicion"] == k] for k in CAMERAS}
    models = ("629", winner) if winner != "629" else ("629", "636T")
    results = describe(data, models)
    individual = {}
    for light, rows in data.items():
        for split in banco636.FRESH:
            group = [r for r in rows if r["replica"] == split]
            bank = split + light
            individual[bank] = check(bank, group, model=winner, reader=predict)
            print(bank, individual[bank], flush=True)
    results["lecturasCPU"] = individual
    totals = sum(x["total"] for x in individual.values())
    results["totalCPU"] = totals
    results["lecturasDiferentes"] = sum(x["cambios"] for x in individual.values())
    (WORK / "Seguimiento636.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
