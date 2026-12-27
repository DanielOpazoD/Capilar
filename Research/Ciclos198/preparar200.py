"""Hazard solo en desarrollo y calibración. No lee el examen."""

import torch
import numpy as np
from bases import DEV, V, ROOT, A, write
from datos186 import transform
from hazard200 import infer_hazard, AXIS


def main():
    torch.set_num_threads(1)
    report = []
    for k in (*DEV, 143):
        with np.load(A / f"celdas{k}.npz") as f:
            z = infer_hazard(transform(f["x"]))
            np.savez(V / f"hz{k}.npz", z=z, keys=f["keys"])
            t = f["y"][:, 1]
            event = t > 0
            report.append((z, event, t))
    z, event, t = [np.concatenate(col) for col in zip(*report)]
    # Para la vía de prefijos se exige riesgo acumulado superior a todo control,
    # reduciendo a la cuarta parte la supervivencia mínima entre controles.
    limit = float(z[~event, -1].min()) * 0.25
    take = z[:, -1] < limit
    print(
        "supervivencia", limit, "admisiones", take.sum(), "falsos", take[~event].sum()
    )
    write(
        ROOT / "Causal.json",
        dict(
            limit=limit,
            development=len(z),
            controls=int((~event).sum()),
            positive=int(event.sum()),
            valid=int(take.sum()),
        ),
    )


if __name__ == "__main__":
    main()
