"""Control exploratorio posterior al sello. No modifica ni recalibra las decisiones."""

import numpy as np, json
from datos543 import read_groups
from grupos544 import DEV
from rutas544 import HERE
from analisis544 import measure, WINDOWS
from lector544 import cuts
from decision544 import choose
from sellar544 import verify

verify()
x, m, _ = read_groups(DEV + ["r1", "r2"])
idx = [i for i, r in enumerate(m) if r["case"] == "detenida"]
x = x[idx]
m = [m[i] for i in idx]
out = {}
for sign in [1, -1]:
    a = x.copy()
    t = a[:, :, 140:141]
    gain = 1 + sign * 0.01 * np.clip(t / 2, 0, 1)
    a[:, :, :75] = (a[:, :, :75] * gain).clip(0, 255)
    y = a[:, :, :75].reshape(len(a), len(t[0]), 25, 3)
    a[:, :, 99:124] *= y.max(-1) < 250
    a[:, :, 137:140] = y.mean(2)
    a[:, :, 145] *= (y[:, :, :, :2].max(-1) < 250).mean(2)
    d = measure(a, m)
    limits = cuts()
    for k, rows in zip(WINDOWS, d):
        fp = [i for i, v in enumerate(rows) if np.isfinite(choose(v, limits)[0])]
        print(sign, k, len(fp), flush=True)
        out[f"{sign}_{k}"] = dict(
            n=len(m), fp=len(fp), hands=len({m[i]["seed"] for i in fp})
        )
(HERE / "auditoria/Rampa.json").write_text(json.dumps(out, indent=2) + "\n")
