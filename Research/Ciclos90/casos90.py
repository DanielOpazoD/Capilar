"""Ejemplos de intervención y pérdidas por mano del examen independiente."""

from evidencia90 import ROOT, CACHE, read, write
import shutil


def build():
    path = ROOT / "r95"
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
    g = next(
        g
        for g in h.values()
        if took(g, 0) and not took(g, 2) and g[2]["idx"] is not None
    )
    all_ok = next(
        g
        for g in h.values()
        if all(
            took(g, j) and abs(g[j]["event"]["t90"] - g[j]["T"]) < 0.5
            for j in range(0, 8, 2)
        )
    )
    examples = []
    for i, (hand, label, parity) in enumerate(
        [
            (g, "Se pierde la lectura con luz móvil", 0),
            (g, "La misma mano con detención", 1),
            (all_ok, "La lectura se mantiene", 0),
        ]
    ):
        clips = []
        for j in range(parity, 8, 2):
            r = hand[j]
            dst = f"r95/reto{i}-{j}.mp4"
            shutil.copyfile(
                CACHE / "estres/reto/clips" / (r["key"] + ".mp4"), ROOT / dst
            )
            clips.append(
                dict(
                    file=dst,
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
