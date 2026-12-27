"""Comparación factorial en todas las tomas con registro. Fijar ventanas antes de ver aciertos."""

import numpy as np
from bancos150 import NEW, names, folder, load_np, ROOT, write, CACHE
from verificar155 import read, suffix
from campo150 import truth


def measure(k):
    bank = names[k]
    rows = [
        r for r in read("Lecturas" + suffix[bank] + ".json") if r["idx"] is not None
    ]
    z = load_np(folder(k) / "152.npz")
    d, c = truth(bank, rows)
    traj = load_np(CACHE / "trayectorias" / f"{bank}.npz")
    ix = {v: i for i, v in enumerate(traj["keys"])}
    ok = np.array([bool(traj["hasBlanching"][ix[r["key"]]]) for r in rows])
    positive = np.array([r["T"] is not None for r in rows])
    slow = np.array([6 <= (r["T"] or 0) < 8 for r in rows])

    def table(s):
        if not s.any():
            return None
        err = z["level"][s] - d[s, None]
        color = 16 * (z["clean"][s] - c[s, None])
        stable = z["stable"][s, :, -1] > 0
        p = positive[s, None]
        # Umbral diagnóstico por rama. No corresponde al lector combinado.
        accepted = (
            stable
            & (z["vote"][s, :, :][:, :, -3:].min(2) > 0)
            & (z["level"][s, :, -3:].max(2) <= 0.1)
        )
        loss = np.logaddexp(0.0, (1 - 2 * p) * z["vote"][s, :, -1].astype(float))
        return dict(
            n=int(s.sum()),
            lastAbs=abs(err[:, :, -3:]).mean((0, 2)).tolist(),
            lastBias=err[:, :, -3:].mean((0, 2)).tolist(),
            allAbs=abs(err).mean((0, 2)).tolist(),
            colorAbs=abs(color).mean((0, 2, 3)).tolist(),
            crossEntropy=loss.mean(0).tolist(),
            rawPositive=(accepted & p).sum(0).tolist(),
            rawFalse=(accepted & ~p).sum(0).tolist(),
        )

    return {
        label: table(s)
        for label, s in dict(
            all=np.ones(len(rows), bool),
            blanching=ok,
            slow=slow,
            controls=~positive,
            near=ok & ~positive & (d.min(1) > 0.1) & (d.min(1) <= 0.12),
        ).items()
    }


if __name__ == "__main__":
    write(ROOT / "r155/Optica.json", {k: measure(k) for k in NEW})
