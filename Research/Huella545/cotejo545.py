"""Verificar la vía corta de cálculo contra la función completa original en las dos muestras."""

import json
import numpy as np
from extraer545 import WORK, HERE
from analisis544 import measure
from lector544 import cuts
from decision544 import choose
from sellar544 import verify


def check(folder):
    xs = []
    public = []
    for file in sorted((folder / "data").glob("*.npz")):
        if not 31090001 <= int(file.stem) <= 31091064:
            continue
        with np.load(file) as z:
            xs.extend(z["x"])
            for m in json.loads(str(z["meta"])):
                public.append(
                    {
                        k: v
                        for k, v in m.items()
                        if k
                        in (
                            "post",
                            "pre",
                            "onset",
                            "quality",
                            "confidence",
                            "second",
                            "veto",
                        )
                    }
                )
    a = np.stack(xs)
    old = np.load(folder / "original.npy")
    assert len(a) == len(old)
    limits = cuts()
    full = np.array([choose(v, limits)[0] for v in measure(a, public)[0]])
    np.testing.assert_allclose(old, full, atol=1e-5, rtol=0, equal_nan=True)
    return dict(
        n=len(old),
        issued=int(np.isfinite(full).sum()),
        difference=float(np.nanmax(abs(old - full))),
    )


if __name__ == "__main__":
    verify()
    out = {k: check(p) for k, p in [("inicial", WORK), ("replica", WORK / "replica")]}
    print(out)
    (HERE / "Cotejo545.json").write_text(json.dumps(out, indent=2) + "\n")
