"""Retos de luz y movimiento con la misma recuperación subyacente por mano."""

from comparar227 import group, ROOT, report, compare
import numpy as np
import json


def analyse():
    rows = group("Nestres")
    hands = [rows[i : i + 8] for i in range(0, 768, 8)]
    for batch in hands:
        assert [r["slot"] for r in batch] == list(range(8))
        assert len({r["seed"] for r in batch}) == 1
        assert len({r["T"] for r in batch[::2]}) == 1 and all(
            r["T"] is None for r in batch[1::2]
        )
    rng = np.random.default_rng(227)
    weights = rng.dirichlet(np.ones(len(hands)), 30000)

    def per(k):
        groups = {
            name: report([r for h in hands for r in h[2 * i : 2 * i + 2]], k)
            for i, name in enumerate(["limpio", "luz", "movimiento", "ambos"])
        }
        changes = {}
        for key, steps in {
            "luz": [(0, 2), (4, 6)],
            "movimiento": [(0, 4), (2, 6)],
            "ambos": [(0, 6)],
        }.items():
            status = []
            dates = []
            shifts = []
            for hand in hands:
                delta = []
                for a, b in steps:
                    u, v = hand[a], hand[b]
                    e1 = compare(u, k)[0]
                    e2 = compare(v, k)[0]
                    delta.append(
                        [
                            int(e2 < 0.5) - int(e1 < 0.5),
                            int(bool(v[k])) - int(bool(u[k])),
                        ]
                    )
                    if u[k] and v[k]:
                        dates.append(abs(v[k]["t90"] - u[k]["t90"]))
                    if "forecast" in u and "forecast" in v:
                        shifts.append(abs(v["proposal226"] - u["proposal226"]))
                status.append(delta)
            z = np.array(status)
            differences = weights @ z.mean(1)
            changes[key] = dict(
                added=int((z[:, :, 0] > 0).sum()),
                lost=int((z[:, :, 0] < 0).sum()),
                netValid=int(z[:, :, 1].sum()),
                delta95=np.quantile(differences[:, 0], [0.025, 0.975]).tolist(),
                common=len(dates),
                maxShift=max(dates, default=None),
                pairedProposals=len(shifts),
                proposalShiftHalfSecond=sum(d >= 0.5 for d in shifts),
            )
        return dict(groups=groups, changes=changes)

    return {k: per(k) for k in ["220", "226"]}


if __name__ == "__main__":
    z = analyse()
    p = ROOT / "Contrastes.json"
    if not p.exists():
        p.write_text(json.dumps(z, indent=1, allow_nan=False) + "\n")
    assert json.loads(p.read_text()) == z
    for k, v in z.items():
        print(k, [(g, s["valid"], s["hit"], s["fp"]) for g, s in v["groups"].items()])
    print(z["226"]["changes"])
