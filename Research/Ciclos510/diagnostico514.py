"""Auditoría secundaria después de puntuar. El lector jamás dispone del gemelo."""

import json
from collections import Counter
from statistics import median
import numpy as np
from rutas514 import HERE
from evaluar514 import ARCHIVE, check
from metricas514 import groups, mark, type_error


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
    rng = np.random.default_rng(514)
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
    gain = [a for a in abstain if a["514"]]
    clocks = [a["origin"] - a["start"] for a in valid if a["origin"] is not None]
    return dict(
        positive=len(r),
        valid=len(valid),
        abstained496=len(abstain),
        followed=len(tracked),
        complete=len(visible),
        partialAllowed=sum(a["visible"]["supported"] for a in tracked),
        new=len(gain),
        newUseful=sum(mark(a, a["514"])["useful"] for a in gain),
        newHands=len({a["seed"] for a in gain}),
        newErrors=dict(Counter(type_error(a, "514") or "acierto" for a in gain)),
        inheritedErrors=dict(
            Counter(type_error(a, "496") for a in sub if type_error(a, "496"))
        ),
        remaining=dict(Counter(a["reason514"] for a in abstain if not a["514"])),
        medianOriginError=median(clocks) if clocks else None,
    )


def previous(rows):
    """Comparación descriptiva con la memoria anterior sobre las mismas señales."""
    from evaluar514 import SIGNALS
    from evaluar508 import blinded
    from soporte507 import support
    from inferir505 import predict
    from metricas514 import measures, curves
    from metricas490 import TAGS
    import torch

    torch.set_num_threads(1)
    rr = []
    with np.load(SIGNALS, allow_pickle=False) as z:
        for tag in TAGS:
            raw = z[tag]
            sub = [r for r in rows if r["tag"] == tag]
            for r, x, s in zip(sub, raw, predict(raw), strict=True):
                pre = blinded(dict(r, visible=support(x)), r["neural"], s)
                assert r["496"] == pre["496"]
                rr.append(dict(r, seq=s, **{"508": pre["508"]}))
    return dict(
        scores505=curves(rr),
        groups={
            k: {name: measures(g, name) for name in ("496", "508", "514")}
            for k, g in groups(rr).items()
            if k
            in ("total", "objetivo", "inferior", "familia_weibull", "familia_doble")
        },
    )


def clocks(sub):
    p = [a for a in sub if a["T"] and 7 <= a["T"] <= 8.5]
    out = {}
    for name, condition in (
        ("tracked", lambda r: r["tracked"]),
        ("confirmed", lambda r: r["first"]["confirmed"]),
    ):
        z = [r for r in p if r["first"]["time"] is not None and condition(r)]
        out[name] = dict(
            n=len(z),
            total=len(p),
            mae=sum(abs(r["first"]["time"] - r["T"]) for r in z) / len(z)
            if z
            else None,
            longErrors=sum(r["first"]["time"] >= 8 > r["T"] for r in z),
            shortErrors=sum(r["first"]["time"] < 8 <= r["T"] for r in z),
        )
    return out


def indistinguishable(rows):
    """Separar identidad de archivo, identidad de píxeles e identidad de entrada."""
    from evaluar514 import SIGNALS
    from evidencia495 import INPUT
    from metricas490 import TAGS
    import hashlib

    pairs = json.loads((HERE / "Colisiones514.json").read_text())["pairs"]
    by = {r["key"]: r for r in rows}
    signals = {}
    with np.load(SIGNALS, allow_pickle=False) as z:
        for tag in TAGS:
            sub = [r for r in rows if r["tag"] == tag]
            for r, x in zip(sub, z[tag], strict=True):
                signals[r["key"]] = hashlib.sha256(x.tobytes()).hexdigest()
    stats = Counter()
    examples = []
    for pair in pairs:
        a, b = pair["key"], pair["control"]
        if a not in by:
            continue
        left, right = by[a], by[b]
        assert (
            left["T"] and right["case"] == "detenida" and left["seed"] == right["seed"]
        )
        matrix = signals[a] == signals[b]
        same = matrix and all(left[k] == right[k] for k in INPUT)
        match = left["514"] == right["514"]
        if same:
            assert match
        stats["pairs"] += 1
        stats["sameMatrix"] += int(matrix)
        stats["sameInput"] += int(same)
        first = pair["first"]
        if first is None or first > 292:
            examples.append(
                dict(
                    seed=pair["seed"],
                    crf=pair["crf"],
                    first=first,
                    T=left["T"],
                    sameMatrix=matrix,
                    sameInput=same,
                    startOffset=left["origin"] - left["start"]
                    if left["origin"] is not None
                    else None,
                    arrival=left["514"],
                    control=right["514"],
                    delta512=abs(left["seq"]["event"] - right["seq"]["event"]),
                )
            )
    assert stats["pairs"] == 144
    return dict(stats=stats, after975=examples)


def main():
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    check(rows)
    lookup = {(r["seed"], r["crf"]): r for r in rows if r["case"] == "detenida"}
    assert len(lookup) == 144
    parts = groups(rows)
    for c in (0, 18, 28):
        parts[f"codec{c}"] = [r for r in rows if r["crf"] == c]
    result = {"columns": ["500", "512@8.25", "512@8.75", "512@9.25", "512@9.75"]}
    result["indistinguishable"] = indistinguishable(rows)
    result["prior"] = previous(rows)
    for k in (
        "familia_weibull",
        "familia_doble",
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
        result[k] = dict(
            funnel=describe(sub), twins=paired(sub, lookup), clocks=clocks(sub)
        )
    (HERE / "Diagnostico514.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
