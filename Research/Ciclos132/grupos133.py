"""Bancos históricos para ajustar y medir. Cada mano siempre en un único pliegue."""

from pathlib import Path
import numpy as np, json

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos132/cache"
FIT = list(range(96, 108))
CAL = [109, 110, 111, 113, "estres", "deriva"]
DEV = [
    "119",
    "119d",
    "119e",
    "125",
    "deriva125",
    "estres125",
    "131",
    "deriva131",
    "estres131",
]
PAST = FIT + CAL + DEV


def write(dest, z):
    Path(dest).write_text(
        json.dumps(z, ensure_ascii=False, allow_nan=False, indent=1) + "\n"
    )


def dataset(new):
    blocks = []
    for j, k in enumerate(PAST):
        data = dict(np.load(CACHE / str(k) / "133.npz", allow_pickle=False))
        if new:
            from rasgos133 import add134

            data.update(
                add134(dict(np.load(CACHE / str(k) / "134.npz", allow_pickle=False)))
            )
        n = len(data["t"])
        # Los tres bancos de cada serie de pruebas comparten pliegue.
        data["batch"] = np.full(n, j)
        data["fold"] = np.full(n, (j if j < 18 else 18 + (j - 18) // 3) % 6)
        blocks.append(data)
    z = {k: np.concatenate([d[k] for d in blocks]) for k in blocks[0]}
    by_hand = {}
    for seed, fold in zip(z["hands"], z["fold"]):
        assert by_hand.setdefault(seed, fold) == fold, seed
    return z


def metrics(data, accept, date):
    t = data["t"]

    def one(group):
        good = group & data["ok"] & accept
        false = group & ~data["ok"] & accept
        e = date[good] - t[good]
        return dict(
            valid=len(e),
            hit=int((abs(e) < 0.5).sum()),
            large=int((abs(e) >= 1).sum()),
            bias=float(e.mean()) if len(e) else None,
            mae=float(abs(e).mean()) if len(e) else None,
            fp=int(false.sum()),
            new=int((false & ~(data["a"] & data["b"] & data["cur"])).sum()),
        )

    middle = (t >= 6) & (t < 8)
    return {
        k: one(g)
        for k, g in [
            ("all", np.ones(len(t), bool)),
            ("middle", middle),
            ("recent", middle & (data["batch"] >= 18)),
            ("stress", data["batch"] == 26),
        ]
    }
