"""Perfiles de desarrollo y verificación. No se exportan identificadores ni videos."""

from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r81"
OLD = HOME.parent / "r80"


def compact(x):
    assert x.shape[-3:] == (39, 150, 4)
    # Conservar zonas interiores y exteriores por separado, más dos referencias.
    return np.concatenate(
        [
            x[..., :13, :],
            x[..., 127:135, :].mean(-2, keepdims=True, dtype="f"),
            x[..., 135:, :].mean(-2, keepdims=True, dtype="f"),
        ],
        axis=-2,
    ).astype("e")


def make():
    rows = sum(
        [json.loads((OLD / (k + ".json")).read_text()) for k in ("dev", "cal")], []
    )
    assert len(rows) == 3000 and len({r["seed"] for r in rows}) == 500
    x = np.zeros((len(rows), 39, 15, 4), "e")
    y = np.zeros((len(rows), 3), "f")
    for i, r in enumerate(rows):
        assert int(r["seed"]) // 10000 == (
            360 if i < 1200 else 361 if i < 2400 else 362
        )
        assert rows[6 * (i // 6)]["seed"] == r["seed"]
        with np.load(OLD / "cal" / (r["key"] + ".npz")) as z:
            valid = z["x"].size > 0
            if valid:
                x[i] = compact(z["x"])
            t = float(r["T"] or 0.0)
            y[i] = [
                valid,
                t > 0,
                t + float(r["start"]) - float(z["start"]) if valid and t else 0.0,
            ]
    with np.load(OLD / "banco80.npz") as a:
        tx = np.concatenate([x[:2400], compact(a["entrena_x"])])
        ty = np.concatenate([y[:2400], a["entrena_label"]])
    out = dict(
        entrena_x=tx, entrena_label=ty, verifica_x=x[2400:], verifica_label=y[2400:]
    )
    for k, v in out.items():
        print(k, v.shape, v.dtype, "válidos", v[:, 0].sum() if v.ndim == 2 else "")
    np.savez_compressed(HOME / "tmp81.npz", **out)
    (HOME / "tmp81.npz").replace(HOME / "banco81.npz")


if __name__ == "__main__":
    make()
