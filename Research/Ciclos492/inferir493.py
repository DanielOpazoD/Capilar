"""Detectar primero si hubo cruce y fecharlo con una segunda red independiente."""

from functools import lru_cache
from hashlib import sha256
import json
import numpy as np
import torch
from rutas496 import HERE
from train494 import Model, moments

FOLDER = HERE / "nube/pesos"
ARMS = ("natural", "balanced", "fast", "slow")


@lru_cache
def load(i):
    f = FOLDER / f"color{i}.npz"
    meta = json.loads(f.with_suffix(".json").read_text())
    if (
        meta["index"] != i
        or meta["arm"] != i // 4
        or meta["sha256"] != sha256(f.read_bytes()).hexdigest()
    ):
        raise ValueError("Pesos no verificados")
    m = Model(i // 4)
    with np.load(f, allow_pickle=False) as z:
        m.load_state_dict({k: torch.from_numpy(z[k]) for k in z.files})
    return m.eval()


def retrospective(w):
    # 38 instantes de 0,50 a 9,75. Buscar el primer instante apoyado también por
    # evidencia posterior. Las posiciones sin suficiente futuro permanecen ausentes.
    if w.shape != (4, 38):
        raise ValueError("Ventanas incompatibles")
    seq = []
    for j in range(38):
        votes = [float(w[k, j + 2 * k]) for k in range(4) if j + 2 * k < 38]
        seq.append(votes)
    times = []
    for k in (0, 1, 2, 3):
        times.append(
            next(
                (
                    0.5 + 0.25 * j
                    for j, v in enumerate(seq)
                    if len(v) > k and min(v[: k + 1]) >= 0.70
                ),
                None,
            )
        )
    return dict(first=times, at8=seq[30], last=[float(u) for u in w[:, -1]])


@torch.inference_mode()
def predict(x):
    if (
        x.ndim != 3
        or x.shape[1:] != (19, 372)
        or len(x) == 0
        or not np.isfinite(x).all()
    ):
        raise ValueError("Se requieren observaciones finitas 19 por 372")
    bins = load(0).bins
    out = []
    for batch in torch.from_numpy(x.astype("f")).split(48):
        a, w, t = map(torch.stack, zip(*(load(i)(batch) for i in range(16))))
        p, m, b, v = moments(t.flatten(0, 1), bins)
        m, b, v = (u.reshape(16, -1) for u in (m, b, v))
        p = p.reshape(16, len(batch), -1)
        a0 = a[:, :, 0].sigmoid()
        a1 = a[:, :, 1].sigmoid()
        prior = w[:, :, :4].sigmoid().mean(0)
        for j in range(len(batch)):
            density = p[:, j].mean(0)
            cdf = density.cumsum(0)

            def quant(q):
                return bins[min(75, int((cdf < q).sum()))].item()

            def summary(sl):
                return dict(
                    event=a0[sl, j].mean().item(),
                    late=v[sl, j].mean().item(),
                    point=m[sl, j].mean().item(),
                    before=b[sl, j].mean().item(),
                )

            arms = {k: summary(slice(i * 4, (i + 1) * 4)) for i, k in enumerate(ARMS)}
            result = summary(slice(None))
            result.update(retrospective(prior[j]))
            result.update(
                arms=arms,
                eventSD=a0[:, j].std().item(),
                stop=a1[:, j].mean().item(),
                lateSD=v[:, j].std().item(),
                pointSD=m[:, j].std().item(),
                beforeSD=b[:, j].std().item(),
                q10=quant(0.1),
                median=quant(0.5),
                q90=quant(0.9),
                advance=a[:, j, 2].mean().item() / 25,
                recovery=w[:, j, 4, -1].mean().item(),
                low=a0[:, j].quantile(0.1).item(),
            )
            out.append(result)
    return out
