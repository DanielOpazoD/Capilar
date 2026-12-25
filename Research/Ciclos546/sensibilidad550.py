"""Pruebas de falsación. No cambian los cortes ni se usan para elegir el lector."""

import json
import numpy as np
from evaluar550 import HERE, PANELS, replay, draw_delta, ARMS
from decision550 import decide


def audit(group):
    d, a, base, _ = replay(group)
    common = d.hit & d.anatomy[:, 4] & a["ok"]
    draw = np.random.default_rng(579).integers(0, len(d.ids), (10000, len(d.ids)))
    e = abs(a["clock"] - d.y[:, None])
    change = draw_delta(e[:, 3] - e[:, 0], common, draw)
    order = np.flatnonzero(common)
    order = order[d.anatomy[order + 3, 4] & a["ok"][order + 3]]
    diff = a["hit"][order] - a["hit"][order + 3]
    res = dict(dynamicVsMean=change, arms={})
    for j, k in enumerate(ARMS):
        # Un mismo corte nominal para medir el daño al ignorar los controles de evidencia.
        b = (a["hit"][:, j] >= 0.5) & a["ok"]
        res["arms"][k] = dict(
            issued=int(b.sum()),
            fp=int((b & (d.y == 0)).sum()),
            early=int((b & (d.y > d.post)).sum()),
            wrong=int((b & ~d.anatomy[:, 4]).sum()),
            hits=int((b & common & (e[:, j] < 0.5)).sum()),
            correctForced=int((common & (e[:, j] < 0.5)).sum()),
            common=int(common.sum()),
            pairedWins=int((diff[:, j] > 0).sum()),
            pairedTies=int((diff[:, j] == 0).sum()),
            pairedTotal=len(order),
        )
    y = decide(a, json.loads((HERE / "Ajuste550.json").read_text())["cut"])
    missing = d.hit & ~np.isfinite(y)
    res["missed"] = dict(
        total=int(missing.sum()),
        gate=int((missing & ~a["eligible"]).sum()),
        cut=int((missing & a["eligible"]).sum()),
        contact=int((missing & ~d.anatomy[:, 4]).sum()),
    )
    return res


if __name__ == "__main__":
    (HERE / "Sensibilidad550.json").write_text(
        json.dumps({k: audit(k) for k in PANELS}, indent=2) + "\n"
    )
