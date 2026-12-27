"""Auditoría secundaria después de puntuar. El lector jamás dispone del gemelo."""

import json
from collections import Counter
from statistics import median
import numpy as np
from rutas508 import HERE
from evaluar508 import ARCHIVE, check
from metricas508 import groups, mark, type_error


def paired(rows, lookup):
    pairs = [(r, lookup[r["seed"], r["crf"]]) for r in rows if r["T"]]
    good = [(r, t) for r, t in pairs if r["valid"] and t["valid"]]
    if not good:
        return {"total": len(pairs), "valid": 0}
    # Evolución de la evidencia de llegada desde las 8,25 a las 9,75 s.
    scores = []
    for a, b in good:

        def evidence(r):
            return [r["neural"]["event"], *r["seq"]["curve"]["event"]]

        scores.append(np.subtract(evidence(a), evidence(b)))
    scores = np.array(scores)
    order = (scores > 0) + 0.5 * (scores == 0)
    # Misma selección de manos en todas las columnas, con todas las codificaciones válidas.
    rng = np.random.default_rng(508)
    counts = np.zeros((10000, order.shape[1] + 1))
    for tag in sorted({a["tag"] for a, b in good}):
        blocks = []
        for seed in sorted({a["seed"] for a, b in good if a["tag"] == tag}):
            block = order[[a["seed"] == seed for a, b in good]]
            blocks.append([len(block), *block.sum(0)])
        counts += rng.multinomial(
            len(blocks), np.full(len(blocks), 1 / len(blocks)), size=len(counts)
        ) @ np.array(blocks)
    prop = counts[:, 1:] / counts[:, :1]
    result = dict(
        total=len(pairs),
        valid=len(good),
        hands=len({a["seed"] for a, b in good}),
        order=order.mean(0).tolist(),
        ties=(scores == 0).sum(0).tolist(),
        medianGap=np.median(scores, axis=0).tolist(),
    )
    for i, key in [(0, "vs500"), (1, "vsFirst")]:
        result[key] = dict(
            delta=float((order[:, -1] - order[:, i]).mean()),
            ci=np.percentile(prop[:, -1] - prop[:, i], [2.5, 97.5]).tolist(),
        )
    return result


def describe(sub):
    r = [a for a in sub if a["T"]]
    valid = [a for a in r if a["valid"]]
    abstain = [a for a in r if not a["496"]]
    tracked = [a for a in abstain if a["valid"] and a["tracked"]]
    visible = [a for a in tracked if a["visible"]["complete"]]
    gain = [a for a in abstain if a["508"]]
    clocks = [a["origin"] - a["start"] for a in valid if a["origin"] is not None]
    return dict(
        positive=len(r),
        valid=len(valid),
        abstained496=len(abstain),
        followed=len(tracked),
        complete=len(visible),
        new=len(gain),
        newUseful=sum(mark(a, a["508"])["useful"] for a in gain),
        newHands=len({a["seed"] for a in gain}),
        newErrors=dict(Counter(type_error(a, "508") or "acierto" for a in gain)),
        inheritedErrors=dict(
            Counter(type_error(a, "496") for a in sub if type_error(a, "496"))
        ),
        remaining=dict(Counter(a["reason508"] for a in abstain if not a["508"])),
        medianOriginError=median(clocks) if clocks else None,
    )


def main():
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    check(rows)
    lookup = {(r["seed"], r["crf"]): r for r in rows if r["case"] == "detenida"}
    assert len(lookup) == 144
    parts = groups(rows)
    for c in (0, 18, 28):
        parts[f"codec{c}"] = [r for r in rows if r["crf"] == c]
    result = {"columns": ["500", "505@8.25", "505@8.75", "505@9.25", "505@9.75"]}
    for k in (
        "total",
        "rapido",
        "inferior",
        "objetivo",
        "posteriores",
        "examen",
        "replica",
        "extra",
        "codec0",
        "codec18",
        "codec28",
    ):
        sub = parts[k]
        result[k] = dict(funnel=describe(sub), twins=paired(sub, lookup))
    (HERE / "Diagnostico508.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
