"""Medir los errores de atribución en dos experimentos aislados del T90."""

import json
import os

import numpy as np
import torch

import luz627
import optica627
from inferir625 import predict
from referencia625 import WORK


def separate(obs, device):
    signals = [obs[k] for k in ("z", "q", "pos")]
    predictions = []
    for i in range(0, len(signals[0]), 160):
        batch = [a[i : i + 160] for a in signals]
        info, color = predict(*batch, device=device)
        if not info["ok"].all():
            raise ValueError("Señales de prueba incompletas")
        predictions.append(color)
    return np.concatenate(predictions)


def study(module, device):
    normal, other = [separate(module.observations(k), device) for k in module.CAMERAS]
    report = module.evaluate(normal, other)
    if module is optica627:
        meta = module.labels("normal")
        # Ejemplos predeterminados por tipo de evento, independientes del rendimiento.
        chosen = []
        for kind in (
            "llega",
            "mixta",
            "sombra",
            "giro",
            "reflejo",
            "detenida",
            "pendiente",
        ):
            ids = np.flatnonzero(meta["caso"] == kind)
            if kind == "llega":
                ids = ids[meta["T90"][ids] > 6]
            chosen.append(int(ids[len(ids) // 2]))
        examples = module.examples(chosen, normal, other)
        with (WORK / "Optica627.json").open("w") as f:
            json.dump(
                {"ejemplos": examples, "metricas": report},
                f,
                allow_nan=False,
                ensure_ascii=False,
            )
    else:
        (WORK / "CambioLuz627.json").write_text(
            json.dumps(report, allow_nan=False, indent=2) + "\n"
        )


if __name__ == "__main__":
    torch.set_num_threads(3)
    for experiment in (optica627, luz627):
        study(experiment, os.environ.get("CAPILAR_624", "cpu"))
