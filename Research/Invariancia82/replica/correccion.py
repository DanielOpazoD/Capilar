"""Hipótesis 82B. Corregir únicamente el reloj, sin modificar ninguna admisión."""

from pathlib import Path
import json
import numpy as np
import torch
from selector82 import GRID, votes, weights
from politica82 import policy, decide
from inferir82 import load, predict
from datos82 import raw, from_video
from sellar82 import verify

ROOT = Path(__file__).resolve().parent


def corrected(event, onset, p, v):
    if not event or event["t90"] <= 4 or v is None:
        return event
    # Sincronizar cada tiempo al inicio estimado de la cifra aceptada.
    times = p[6:, :38] @ GRID
    expert = float(np.median(times))
    target = float(np.median([expert, v[1], v[2]])) + onset - event["onset"]
    # Mezcla paulatina desde 4 s. Limitar el cambio a un intervalo de muestreo.
    w = min(1.0, (event["t90"] - 4) / 2) * 0.5
    change = float(np.clip(w * (target - event["t90"]), -0.25, 0.25))
    return dict(event, t90=float(np.clip(event["t90"] + change, 0.5, 9.9)))


def main():
    verify()
    torch.set_num_threads(3)
    rr, full = raw({"replica82": range(3710001, 3710097)})
    x, z, old, phys = from_video(rr, full)
    net = predict(load(), x)
    v = votes(z, old, phys, net, weights())
    for r in rr:
        i = r["idx"]
        a = None if i is None else v[i]
        e, why = decide(r["base"], r["onset"], a, policy())
        r.update(
            event=e,
            reason=why,
            adjusted=corrected(e, r["onset"], None if i is None else net[i], a),
        )
    (ROOT / "Lecturas.json").write_text(
        json.dumps(rr, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
