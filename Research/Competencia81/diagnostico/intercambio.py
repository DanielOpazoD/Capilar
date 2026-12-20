"""Intervenir solo los errores visibles para el selector, tras el examen."""
import json
from pathlib import Path

from datos81 import unpack
from evaluar61 import score, stats
from politica81 import decide, policy
from selector81 import votes, weights
from sellar81 import verify
from tejido81 import physical


def run():
    verify()
    rr, x, z, p, e = unpack("examen81")
    phys = physical(x)
    main = [r for r in rr if r["group"] != "inversion"]
    twin = e.copy()
    pairs = 0
    for k in range(0, len(main), 6):
        for j in (k, k + 2):
            a, b = main[j:j+2]
            assert a["seed"] == b["seed"] and a["T"] and b["mode"] in ("brusca", "suave")
            i, h = a["idx"], b["idx"]
            if i is not None and h is not None:
                twin[i], twin[h] = e[h], e[i]
                pairs += 1
    assert pairs == 238
    result = {}
    for label, errors in (("original", e), ("twin", twin), ("reverse", e[..., ::-1])):
        v = votes(z, p, errors, phys, weights())
        scored = []
        for r in main:
            i = r["idx"]
            event, _ = decide(r["base"], r["onset"], None if i is None else v[i], policy())
            scored.append((r, score(r, event)))
        result[label] = stats(scored)
    assert result["original"]["valid"] == 29 and result["original"]["hit"] == 22
    Path(__file__).with_name("Intercambio.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(result)


if __name__ == "__main__":
    run()
