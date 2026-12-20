"""80B. Exclusivamente nueva evidencia tardía del mismo episodio."""

import json
from pathlib import Path
import numpy as np
from experto80 import votes, confidence, weights
from capas80 import features, appearance
from inferir80 import HOME, load, predict
from previo80 import sense

ROOT = Path(__file__).resolve().parent


def calibrate():
    f = np.load(HOME / "estudio.npz")
    v, t, train = f["v"], f["t"], f["train"]
    s, q = confidence(v)
    group = q & (~train) & (v[:, 0] >= 6)
    neg = group & ((t <= 0) | (t > 9.9))
    bound = float(s[neg].max())
    rule = dict(
        cut=bound + 0.5, margin=0.5, maxControl=bound, n=int(neg.sum()), minSeconds=6
    )
    (ROOT / "Umbral.json").write_text(json.dumps(rule, indent=1))


def signal(p, f):
    v = votes(*features(p, f), weights())
    score, ok = confidence(v)
    return np.column_stack([v[:, 0], score, ok, v[:, 10]])


def decide(old, start, z, rule):
    if z is None:
        return old
    med, score, ok, corrected = z
    if not ok or med < rule["minSeconds"] or score <= rule["cut"]:
        return old
    if abs(med - corrected) > 0.50:
        return old
    t = 0.5 * (med + corrected)
    if not 6 <= t <= 9.55:
        return old
    if old:
        if (
            old["t90"] < 6
            or abs(old["t90"] - t) > 0.50
            or abs(old["onset"] - start) > 0.10
        ):
            return old
        t = 0.5 * (old["t90"] + t)
    return dict(t90=float(t), onset=float(start), at=float(start + 9.9))


class Lector80B:
    def __init__(self):
        from validar import verify

        verify()
        self.nets = load()
        self.rule = json.loads((ROOT / "Umbral.json").read_text())

    def analizar(self, path):
        row, x = sense(path)
        if x is None:
            return row["event"]
        z = signal(predict(self.nets, x[None]), appearance(x[None]))[0]
        return decide(row["event"], row["seg"]["start"], z, self.rule)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--calibrar"]:
        calibrate()
    else:
        reader = Lector80B()
        for path in sys.argv[1:]:
            print(
                json.dumps(
                    dict(experimental=True, medicion=reader.analizar(Path(path)))
                )
            )
