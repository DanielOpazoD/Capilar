"""Una toma, dos fuentes moduladas y tres estimadores de tiempo. Solo investigación."""

import sys

import numpy as np

from banco584 import WORK
from reglas587 import gates, net, reference


def hybrid(q, p):
    h = net(p[:, 2:].reshape(-1, 8, 13))
    good, amp, agree, _, _, bright = gates(q)
    t = 0.55 * h["clock"] + 0.35 * q["t"] + 0.10 * q["dual"]
    evidence = (
        (q["margin0"] > 0)
        & (q["independent"] > 1.60)
        & (q["activeMargin"] > 3)
        & (q["last"] < 0.097)
    )
    within = (
        (t > 0)
        & (t + 1.2 * q["sigma"] < 7.99)
        & (q["t"] < 8)
        & (q["dual"] < 8)
        & (q["sigma"] < 0.26)
    )
    consensus = (abs(h["clock"] - q["t"]) < 0.4) & (h["sd"] < 0.19)
    confident = (h["support"] > 0.925) & (h["weak"] > 0.77)
    steps = [
        ("señal incompleta", q["valid"]),
        ("ruido o testigos", good),
        ("amplitud incompatible", amp),
        ("luces discordantes", agree),
        ("sin cruce sostenido", evidence),
        ("incertidumbre temporal", within),
        ("relojes discordantes", consensus),
        ("respaldo neuronal insuficiente", confident),
        ("intensidad incompatible", bright),
    ]
    mask = np.stack([m for _, m in steps], axis=1)
    reason = np.select(
        [~m for _, m in steps], [k for k, _ in steps], default="candidata"
    )
    return {
        "c588": np.where(mask.all(1), t, np.nan),
        "sinBrillo": np.where(mask[:, :-1].all(1), t, np.nan),
        "motivo": reason,
        "fallos": np.array(
            [" | ".join(n for n, s in steps if not s[j]) for j in range(len(t))]
        ),
        "indice": h["support"],
        "minimo": h["weak"],
        "relojRed": h["clock"],
        "sdRed": h["sd"],
        **{
            k: q[k]
            for k in [
                "t",
                "dual",
                "t0",
                "t1",
                "t2",
                "sigma",
                "relativeBrightness",
                "peakBrightness",
                "activeMargin",
                "independent",
                "ratioAB",
                "sigAB",
            ]
        },
    }


def batch(name):
    q = dict(np.load(WORK / f"{name}_fis.npz"))
    p = np.load(WORK / f"{name}_redes.npy")
    z = hybrid(q, p)
    np.savez(WORK / f"{name}_decision.npz", **reference(q, p), **z)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        batch(name)
