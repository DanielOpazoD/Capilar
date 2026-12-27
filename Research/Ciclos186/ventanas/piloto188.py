"""Aísla si la diferencia aparece por la imagen de color o por el registro."""

from unittest.mock import patch
import json
import numpy as np
import extraer188 as w


def pilot():
    folder = w.folders(191)[-1]
    ks = [
        row["key"]
        for row in json.loads((folder / "reto" / "9500002.json").read_text())[4:6]
    ]
    i = 17

    def test(k, fix=None, posterior=True):
        with np.load(folder / "raw" / (k + ".npz")) as f:
            raw = f["x"]
        capture = {}
        original = w.locations

        def coords(p):
            capture["coords"] = original(p)
            return capture["coords"] if fix is None else fix

        with patch.object(w, "locations", coords):
            capture["x"], capture["start"] = w.intermedio(
                folder / "reto" / "clips" / (k + ".mp4"), raw, posterior=posterior
            )
        return capture

    a, b = [test(k) for k in ks]
    fixed = test(ks[1], a["coords"])
    a2, b2 = [test(k, posterior=False) for k in ks]
    j = 2 * i + 1
    assert a["start"] == b["start"] == fixed["start"]

    def maximum(u, v):
        return float(abs(u - v).max())

    diff = maximum(a["x"][j], b["x"][j])
    correction = maximum(a["x"][j], fixed["x"][j])
    return dict(
        window=j,
        close=a["start"] + 0.625 + j * 0.125,
        coordinates=[
            maximum(a["coords"][m], b["coords"][m]) for m in [0, i + 1, i + 2]
        ],
        before=diff,
        withSameCoords=correction,
        previousOnly=maximum(a2["x"][j], b2["x"][j]),
    )


if __name__ == "__main__":
    out = pilot()
    assert out["before"] > 0 and out["withSameCoords"] == 0 and out["previousOnly"] == 0
    print(json.dumps(out, indent=2))
