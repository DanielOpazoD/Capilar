"""Ejemplos de intervención y pérdidas por mano del examen independiente."""

from campo96 import ROOT, CACHE, read, write
import shutil


def build():
    path = ROOT / "r101"
    h = {}
    for r in read(path / "LecturasReto.json"):
        h.setdefault(r["seed"], {})[r["slot"]] = r

    def took(g, i):
        return g[i]["event"] is not None

    transitions = {}
    for a, b in [(0, 2), (0, 4), (4, 6), (2, 6)]:
        transitions[f"{a}-{b}"] = dict(
            lost=sum(took(g, a) and not took(g, b) for g in h.values()),
            gained=sum(not took(g, a) and took(g, b) for g in h.values()),
            both=sum(took(g, a) and took(g, b) for g in h.values()),
            noInputAfterLoss=sum(
                took(g, a) and not took(g, b) and g[b]["idx"] is None
                for g in h.values()
            ),
        )
    write(path / "Cambios.json", transitions)
    complete = [g for g in h.values() if all(r["idx"] is not None for r in g.values())]
    g = next((g for g in complete if took(g, 0) and not took(g, 2)), complete[0])
    all_ok = max(
        complete,
        key=lambda g: sum(
            bool(took(g, j) and abs(g[j]["event"]["t90"] - g[j]["T"]) < 0.5)
            for j in range(0, 8, 2)
        ),
    )
    import numpy as np

    curves = CACHE / "101"
    with np.load(curves / "curvas-estres.npz") as f:
        bank = dict(f)
    lookup = {v: i for i, v in enumerate(bank.pop("keys"))}
    for k in range(96, 101):
        bank[str(k)] = np.load(curves / f"curvas-estres-{k}.npy", mmap_mode="r")

    def traces(key):
        return {
            name: (mat[lookup[key]].reshape(38, 13, 3).astype(float) * 16.0)
            .round(3)
            .tolist()
            for name, mat in bank.items()
        }

    examples = []
    for i, (hand, label, parity) in enumerate(
        [
            (g, "Recuperación y foco móvil", 0),
            (g, "La misma mano con detención", 1),
            (all_ok, "Mayor concordancia", 0),
        ]
    ):
        clips = []
        for j in range(parity, 8, 2):
            r = hand[j]
            dst = f"r101/reto{i}-{j}.mp4"
            shutil.copyfile(
                CACHE / "estres/reto/clips" / (r["key"] + ".mp4"), ROOT / dst
            )
            clips.append(
                dict(
                    file=dst,
                    traces=traces(r["key"]),
                    zero=r["start"],
                    title=r["condition"],
                    t=(r["event"] or {}).get("t90"),
                )
            )
        examples.append(
            dict(
                clips=clips,
                label=label,
                truth=hand[parity]["T"],
                seed=hand[parity]["seed"],
            )
        )
    return examples
