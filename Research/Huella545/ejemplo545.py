"""Primera mano del examen, evolución completa CRF 18. Solo geometría sintética."""

import json, joblib
import numpy as np
from extraer545 import HERE, WORK
from huella545 import masks, anchor_mask, probabilities, support, FIXED
from malla545 import UV

s = 31090001
with np.load(WORK / f"data/{s}.npz") as f:
    m = json.loads(str(f["meta"]))[1]
    p = probabilities(joblib.load(WORK / "spatial.local"), f["desc"][1])
a = anchor_mask(masks(s), m)
c = np.array(m["center"]) * [108, 192]
r = m["rad"] * 108
# Perfil de la máscara verdadera, con centro y radio estimados.
u = (np.arange(240) + 0.5 - 120) / 96
xy = ((c[:, None] + u * r + 0.5) * a.shape[1] / 108).astype(int)
mask = np.full((240, 240), 4)
ok = np.where((xy[0] >= 0) & (xy[0] < a.shape[1]))[0]
mask[:, ok] = a[xy[1].clip(0, a.shape[0] - 1)[:, None], xy[0, ok][None]]
print("contacto", m["confidence"], r)
(HERE / "Ejemplo545.json").write_text(
    json.dumps(
        dict(
            mask="".join(str(i) for i in mask.ravel()),
            uv=UV.tolist(),
            areas={
                k: np.flatnonzero(support(k, p)).tolist() for k in [*FIXED, "huella"]
            },
        )
    )
)
