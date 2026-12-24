"""Contrastes cinéticos con IC por mano. El reloj relativo carece de origen."""

import json

import numpy as np

from datos414 import HERE, Y

TIMES = np.asarray([6.5, 7.5, 8.5])
HANDS = np.arange(30904001, 30904013)
# Mismas extracciones para los lectores y para sus diferencias pareadas.
BOOT = np.random.default_rng(418).integers(0, len(HANDS), (10000, len(HANDS)))


def means_by_hand(values, seeds):
    """Todas las manos tienen el mismo número de contrastes de cada tipo."""
    values = np.asarray(values, dtype=float)
    assert values.shape == seeds.shape and np.isfinite(values).all()
    by_hand = np.stack([values[seeds == s] for s in HANDS])
    assert by_hand.size == len(values) and by_hand.shape[1] > 0
    return by_hand.mean(1)


def ci(hands):
    samples = hands[BOOT].mean(1)
    return np.quantile(samples, [0.025, 0.975]).tolist()


def check(d):
    assert np.array_equal(np.unique(d["seed"]), HANDS)
    assert d["X"].shape == (288, 38, 124)
    assert d["valid"].all() and np.isfinite(d["X"]).all()
    ids, pairs = d["trios"], d["formas"]
    assert ids.shape == (96, 3) and pairs.shape == (144, 2)
    for idx in (ids, pairs):
        assert np.array_equal(np.sort(idx.ravel()), np.arange(288))
        for k in ("seed", "motion", "crf", "light", "glove", "contrast", "start"):
            assert (d[k][idx] == d[k][idx[:, 0], None]).all()
    assert (d["double"][ids] == d["double"][ids[:, 0], None]).all()
    assert (d["T"][ids] == TIMES).all()
    assert (d["double"][pairs] == [False, True]).all()
    assert (d["T"][pairs[:, 0]] == d["T"][pairs[:, 1]]).all()
    lookup = dict(pairs)
    trios = set(map(tuple, ids))
    for tr in ids[~d["double"][ids[:, 0]]]:
        assert tuple(lookup[i] for i in tr) in trios


def summarize(d, pred, relative=False):
    """Primero diferencias dentro de cada trío. Solo la mediana admite T absoluto."""
    ids, pairs = d["trios"], d["formas"]
    p = np.asarray(pred, dtype=float)
    assert p.shape == (288,) and np.isfinite(p).all()
    a = p[ids]
    steps = np.diff(a, axis=1)
    delta = a[:, 2] - a[:, 0]
    ordered = np.all(steps > 0, axis=1)
    s = d["seed"][ids[:, 0]]
    stats = {
        "orderedRate": means_by_hand(ordered, s),
        "delta": means_by_hand(delta, s),
        "maeDelta": means_by_hand(abs(delta - 2), s),
        "firstStep": means_by_hand(steps[:, 0], s),
        "secondStep": means_by_hand(steps[:, 1], s),
        "maeStep": means_by_hand(abs(steps - 1).mean(1), s),
    }
    result = {
        "ordered": int(ordered.sum()),
        "positive": int((delta > 0).sum()),
        "n": len(a),
        "hands": stats["delta"].tolist(),
    }
    # La diferencia de diferencias compara las dos formas sin mezclar sus orígenes.
    starts = {v: i for i, v in enumerate(ids[:, 0])}
    hill, doble = pairs[d["T"][pairs[:, 0]] == TIMES[0]].T
    i = [starts[h] for h in hill]
    j = [starts[b] for b in doble]
    assert len(i) == len(j) == 48 and np.array_equal(s[i], s[j])
    stats["formaDelta"] = means_by_hand(delta[j] - delta[i], s[i])
    stats["formaDeltaAbs"] = means_by_hand(abs(delta[j] - delta[i]), s[i])
    if not relative:
        stats["mae"] = means_by_hand(abs(a - TIMES).mean(1), s)
        result["predictions"] = a.tolist()
        result["means"] = a.mean(0).tolist()
        hill, doble = pairs.T
        diff = p[doble] - p[hill]
        sp = d["seed"][hill]
        stats["formaBias"] = means_by_hand(diff, sp)
        stats["formaMAE"] = means_by_hand(abs(diff), sp)
        result["forma"] = {
            "n": len(diff),
            "dobleMenosHill": float(diff.mean()),
            "absoluta": float(abs(diff).mean()),
            "porT": {},
        }
        for t in TIMES:
            selected = d["T"][hill] == t
            bias = means_by_hand(diff[selected], sp[selected])
            absolute = means_by_hand(abs(diff[selected]), sp[selected])
            result["forma"]["porT"][str(t)] = {
                "n": int(selected.sum()),
                "dobleMenosHill": float(bias.mean()),
                "absoluta": float(absolute.mean()),
                "ic95Bias": ci(bias),
                "ic95Abs": ci(absolute),
            }
    result.update({k: float(v.mean()) for k, v in stats.items()})
    result["ic95"] = {k: ci(v) for k, v in stats.items()}
    return result, stats


def compare(stats, ref):
    """Cada contraste se calcula en las mismas doce manos antes del remuestreo."""
    out = {}
    for k, v in stats.items():
        diff = v - ref[k]
        out[k] = {"change": float(diff.mean()), "ic95": ci(diff)}
    return out


def run():
    if not __debug__:
        raise RuntimeError("Se requieren comprobaciones activas")
    import torch
    from inferir408 import predict as previous

    from inferir414 import NAMES, predict
    from lector418 import verify

    verify()
    torch.set_num_threads(1)
    with np.load(Y / "velocidad/velocidad418.npz", allow_pickle=False) as f:
        d = dict(f)
    check(d)
    old = previous(d["X"])
    new = predict(d["X"])
    ref, stats = summarize(d, [r["conjunto"]["median"] for r in old])
    result = {"412": ref}
    for k in NAMES:
        row, data = summarize(d, [r[k]["median"] for r in new])
        row["vs412"] = compare(data, stats)
        speed, relative = summarize(d, [r[k]["speed"] for r in new], relative=True)
        speed["vs412"] = compare(relative, stats)
        speed["vsMedian"] = compare(relative, data)
        row["speed"] = speed
        result[k] = row
    (HERE / "Velocidad418.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
    for k, r in result.items():
        print(
            k,
            r["ordered"],
            *[round(r[j], 3) for j in ["delta", "maeDelta", "mae", "formaMAE"]],
        )
        if "speed" in r:
            q = r["speed"]
            print(
                "  speed", q["ordered"], round(q["delta"], 3), round(q["maeDelta"], 3)
            )


if __name__ == "__main__":
    run()
