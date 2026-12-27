"""Análisis secundario de puntuaciones internas. Ninguna decisión ni selección nueva."""

from aprender123 import MODES, targets, inputs, probabilities, summary, advise
from bancos120 import folder, ROOT, read, write, load_np, NEW, CACHE
from sello124 import check


def main():
    check()
    result = {}
    for k in NEW:
        dest = folder(k)
        rows = [r for r in read(dest / "rows.json") if r["idx"] is not None]
        t, ok = targets(rows)
        p, u = load_np(dest / "prev.npz"), load_np(dest / "122.npz")
        result[k] = {}
        for mode in MODES:
            models = read(CACHE / (mode + ".json"))
            z = probabilities(models, *inputs(p, u, mode))
            score = summary(z, advise(p, u, z), t, ok)
            result[k][mode] = score
            print(
                k,
                mode,
                round(score["brier"], 5),
                round(score["slow"]["when"]["mae"], 4),
                score["slow"]["when"]["hit"],
                score["best10"]["fp"],
            )
    write(ROOT / "r125/Aporte.json", result)


if __name__ == "__main__":
    main()
