"""Separar sensibilidad al rebote y error de tiempo, sin seleccionar otro lector."""

import numpy as np
import torch
from motor import observations
from cadena import fixed, infer
from datos import read, write, ROOT, CACHE


def run():
    torch.set_num_threads(2)
    rr = read(ROOT / "r89/Lecturas.json")
    with np.load(CACHE / "89/perfiles.npz") as f:
        a = observations(rr, f["x"], f["v"], f["rgb"])
    nets, _, mod = fixed(88)
    p, t, logits, _, _ = infer(mod, nets, a)
    prob = np.exp(logits[:, :, 0] - np.logaddexp.reduce(logits, axis=2))
    dates = (p * t).sum(2)
    result = {}
    for i, penalty in enumerate([0, 0.15, 0.50, 1.20]):
        cols = slice(i * 3, i * 3 + 3)
        times = dates[:, cols].mean(1)
        q = prob[:, cols].mean(1)
        exams = {}
        for name, L, H in [("all", 0, 10), ("slow", 6, 10)]:
            pairs = []
            for j in range(0, len(rr), 10):
                for l, r in [(0, 6), (2, 7)]:
                    left, right = rr[j + l], rr[j + r]
                    if None in [left["idx"], right["idx"]] or not L <= left["T"] < H:
                        continue
                    pairs.append(
                        [
                            times[z["idx"]] + z["onset"] - z["start"] - z["T"]
                            for z in [left, right]
                        ]
                    )
            delta = np.array(pairs)
            exams[name] = dict(
                n=len(pairs),
                shift=float(abs(delta[:, 0] - delta[:, 1]).mean()),
                mae=float(abs(delta).mean()),
                bothHit=int((abs(delta).max(1) < 0.5).sum()),
            )
        for slot in [8, 9]:
            shift = [
                abs(q[l["idx"]] - q[r["idx"]])
                for l, r in zip(rr[3::10], rr[slot::10])
                if None not in (l["idx"], r["idx"])
            ]
            exams[str(slot)] = dict(n=len(shift), evidenceShift=float(np.mean(shift)))
        result[str(penalty)] = exams
    write(ROOT / "r89/Consistencia.json", result)


if __name__ == "__main__":
    run()
