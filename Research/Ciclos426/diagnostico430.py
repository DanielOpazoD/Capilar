"""Contrastes cinéticos con IC por mano. El reloj relativo carece de origen."""

import json

import numpy as np

from datos426 import HERE, ZZ

TIMES = np.asarray([6.5, 7.5, 8.5])
HANDS = np.arange(31006001, 31006013)
# Mismas extracciones para los lectores y para sus diferencias pareadas.
BOOT = np.random.default_rng(430).integers(0, len(HANDS), (10000, len(HANDS)))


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
        assert np.issubdtype(idx.dtype, np.integer)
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
    """Primero diferencias dentro de cada trío. Se omite el T absoluto de speed."""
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
        for j, t in enumerate(TIMES):
            err = a[:, j] - t
            stats[f"mae{int(10 * t)}"] = means_by_hand(abs(err), s)
            stats[f"bias{int(10 * t)}"] = means_by_hand(err, s)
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


def evaluate(d, old, new, names):
    """Mismos videos y comparaciones pareadas. Cada ancla usa su propia mediana."""
    check(d)
    assert tuple(names) == ("base426", "frontera", "compresion", "ambos", "conjunto")
    ref, stats = summarize(d, [r["conjunto"]["median"] for r in old])
    old_speed, old_relative = summarize(
        d, [r["conjunto"]["speed"] for r in old], relative=True
    )
    old_speed["vsMedian"] = compare(old_relative, stats)
    ref["speed"] = old_speed
    result = {"418": ref}
    for k in names:
        row, data = summarize(d, [r[k]["median"] for r in new])
        row["vs418"] = compare(data, stats)
        speed, relative = summarize(d, [r[k]["speed"] for r in new], relative=True)
        speed["vs418"] = compare(relative, stats)
        speed["vs418Speed"] = compare(relative, old_relative)
        speed["vsMedian"] = compare(relative, data)
        row["speed"] = speed
        anchored, absolute = summarize(d, [r[k]["anchored"] for r in new])
        anchored["vs418"] = compare(absolute, stats)
        anchored["vsMedian"] = compare(absolute, data)
        row["anchored"] = anchored
        result[k] = row
    return result


def run():
    if not __debug__:
        raise RuntimeError("Se requieren comprobaciones activas")
    import torch
    from inferir414 import predict as previous

    from inferir426 import NAMES, predict
    from lector430 import verify

    verify()
    torch.set_num_threads(1)
    with np.load(ZZ / "velocidad/velocidad430.npz", allow_pickle=False) as f:
        d = dict(f)
    check(d)
    from inferir420 import predict as baseline

    import ancla426

    x = d["X"]
    old = previous(x)
    result = evaluate(d, old, predict(x), NAMES)
    _ref, stats = summarize(d, [r["conjunto"]["median"] for r in old])
    clock = ancla426.predict(x, old)
    before = baseline(x)
    for name, values in (
        ("424", [r["conjunto"]["median"] for r in before]),
        ("fijo426", clock),
        ("ancla424", [r["conjunto"]["anchored"] for r in before]),
    ):
        row, dd = summarize(d, values)
        row["vs418"] = compare(dd, stats)
        result[name] = row
    tmp = HERE / "Velocidad430.tmp"
    tmp.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    tmp.replace(HERE / "Velocidad430.json")
    for k, r in result.items():
        for title, row in (
            (k, r),
            ("  speed", r.get("speed")),
            ("  anchored", r.get("anchored")),
        ):
            if row is not None:
                print(
                    title,
                    row["ordered"],
                    *[
                        round(row[j], 3)
                        for j in ("delta", "maeDelta", "mae", "formaMAE")
                        if j in row
                    ],
                )


if __name__ == "__main__":
    run()
