"""Chequeo local sobre las dos localizaciones archivadas en 545. Solo produce recuentos privados."""

from contacto546 import WORK, Z
import numpy as np
import json
from canales547 import quality, relative, STEPS


def check(which):
    with np.load(WORK / f"private-{which}.npz") as z:
        raw, x, p = z["raw"], z["x"], z["p"]
        stats = json.loads(str(z["stats"]))
    keep = p[:, 0] >= 0.60
    take = x[:, 140] >= 0.599
    q = quality(raw[take][:, keep, :3]).min(0)
    reliable = q > 0.35
    _, qref = relative(x[None], raw[None])[:2]
    signal = qref[0, x[STEPS, 140] >= 0.599][:, keep].min(0) > 0.35
    return dict(
        support=int(keep.sum()),
        allMeans=int(reliable.all(1).sum()),
        bgMeans=int(reliable[:, :2].all(1).sum()),
        full=int(signal.all(1).sum()),
        bg=int(signal[:, :2].all(1).sum()),
        multiAnchor=bool(stats["confidence"] < 0.90 or stats["second"] > 0.05),
        grid=stats["center"],
    )


if __name__ == "__main__":
    report = {k: check(k) for k in ["auto", "prior"]}
    (Z / "privado.json").write_text(json.dumps(report))
    print(report)
