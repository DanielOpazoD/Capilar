"""Auditoría de desarrollo, sólo 125. Desplazar el perfil no equivale a desplazar el video."""

import numpy as np
import torch
from bancos126 import historical, source, inputs, folder, load_np, read, write, ROOT
from inferir128 import infer, load
from motor129 import run
from evidencia108 import sigmoid


def audit():
    torch.set_num_threads(1)
    rows, p, u, _ = historical("125")
    w = load_np(folder("125") / "128.npz")
    x = np.load(source("125") / "x.npy")
    a, b, _, start = inputs(rows)
    policy = read(ROOT / "r130/Politica.json")
    base, _, _, g = run(a, b, start, p, u, w, policy)
    replace = {}
    for t in [0.5, 3.999, 4.001, 5.799, 5.801, 7.699, 7.701, 9.75]:
        # Mantener fijas las inferencias binarias. Sustituir tiempos, incluso los heredados.
        def swap(values):
            return [dict(r, t90=t) if r else None for r in values]

        def modify(d):
            return {
                k: np.full_like(v, t)
                if k
                in [
                    "direct",
                    "expected",
                    "condition",
                    "local",
                    "refined",
                    "modal",
                    "peak",
                ]
                or k.endswith(("_late", "_peak"))
                else v
                for k, v in d.items()
            }

        pp = modify(p)
        pp["v"] = p["v"].copy()
        pp["v"][:, :4] = t
        e, _, _, f = run(swap(a), swap(b), start, pp, modify(u), modify(w), policy)
        assert np.array_equal(f["margin"], g["margin"])
        replace[t] = sum(bool(i) != bool(j) for i, j in zip(e, base))
        assert replace[t] == 0
    nets = load()
    t = np.array([r["T"] or -1 for r in rows])
    groups = dict(control=t < 0, middle=(t >= 6) & (t < 8), early=(t >= 1) & (t < 6))
    # El test sólo mueve la rama 128. Los votos heredados permanecen fijos.
    tests = {}
    for drift in (0, 0.1):
        xx = x.copy()
        xx[:, 18:, 193::4] += drift

        def prediction(offset):
            obs = xx[:, np.clip(np.arange(38) - offset, 0, 37)]
            model = infer(nets, obs)
            _, _, z, s = run(a, b, start, p, u, model, policy)
            return dict(
                exists=sigmoid(model["exists"]).mean(1),
                margin=s["margin"],
                emit=s["admitted"],
                date=z[policy["clock"]],
            )

        left = prediction(-2)
        right = prediction(2)

        def summarize(idx):
            result = dict(
                n=int(idx.sum()),
                on=int((idx & ~left["emit"] & right["emit"]).sum()),
                off=int((idx & left["emit"] & ~right["emit"]).sum()),
            )
            for key in ["exists", "margin", "date"]:
                delta = (right[key] - left[key])[idx]
                result[key] = dict(
                    mean=float(delta.mean()), absolute=float(abs(delta).mean())
                )
            return result

        tests[str(drift)] = {name: summarize(ix) for name, ix in groups.items()}
    write(ROOT / "r129/Desplazamiento.json", dict(n=len(t), swap=replace, shift=tests))


if __name__ == "__main__":
    audit()
