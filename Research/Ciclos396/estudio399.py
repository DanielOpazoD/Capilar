"""Intervenciones históricas sobre iluminación, movimiento, códec y recuperación."""

import json
from pathlib import Path

import numpy as np

from local399 import extract, fields, parameters

HERE = Path(__file__).resolve().parent


def methods(z):
    from luz378 import _COEF, _chroma, _project, _references

    ref = np.asarray(z["ref"], float)
    q = np.asarray(z["confidence"], float)
    base, design, _ = fields(z)
    out = extract(z).astype(float)
    gain = _project(_chroma((ref @ _COEF).clip(-20, 20)))
    mix = _project(_references(ref, q)[3])
    witness = np.einsum("ntij,ij->nti", design[..., :8], parameters()[:, :8]).clip(
        -6, 6
    )
    return {
        "input": base,
        "mix378": base + (gain - mix)[..., None],
        "global": base - witness,
        "local": 25 * out[:, :, :13],
    }, out[:, :, 13:]


def pairs(rows, axis):
    slots = {}
    for i, r in enumerate(rows):
        key = (
            r["seed"],
            r["family"],
            r["slot"],
            r["light"],
            r.get("motion", 0),
            r["crf"],
        )
        assert key not in slots
        slots[key] = i
    items = []
    for key, i in slots.items():
        r = rows[i]
        other = list(key)
        if axis == "event":
            if r["case"] != "detenida":
                continue
            other[2] = r["match"]
        else:
            slot, base = {"light": (3, "estable"), "motion": (4, 0), "codec": (5, 18)}[
                axis
            ]
            if key[slot] == base:
                continue
            other[slot] = base
        j = slots[tuple(other)]
        s = rows[j]
        assert s["seed"] == r["seed"]
        if axis == "event":
            assert s["case"] == "llega"
            ref = np.asarray(r["latent"])
            expected = np.maximum(s["latent"], ref.min())
            dif = np.abs(ref - expected)
            # El truncamiento se aplica antes de interpolar al cuarto de segundo.
            idx = np.flatnonzero(dif > 2e-5)
            assert len(idx) <= 1
            if len(idx):
                t = int(idx[0])
                assert 0 < t < len(ref) - 1 and dif[t] < 0.001
                assert s["latent"][t - 1] >= ref.min() >= s["latent"][t + 1]
        else:
            assert s["raw"] == r["raw"] and s["case"] == r["case"]
        items.append((i, j))
    return np.asarray(items, int).reshape(-1, 2).T


def ci(vals, seed):
    _, inv = np.unique(seed, return_inverse=True)
    totals = np.bincount(inv, weights=vals)
    sizes = np.bincount(inv)
    rng = np.random.default_rng(399)
    idx = rng.integers(len(totals), size=(5000, len(totals)))
    boot = totals[idx].sum(1) / sizes[idx].sum(1)
    return {
        "change": float(np.mean(vals)),
        "interval": np.percentile(boot, [2.5, 97.5]).tolist(),
    }


def analysis(rows, z, axes):
    values, aux = methods(z)
    seeds = np.array([r["seed"] for r in rows])
    out = {
        "attempts": len(rows),
        "valid": int(z["valid"].sum()),
        "hands": len(set(seeds)),
    }
    for axis in axes:
        a, b = pairs(rows, axis)
        valid = z["valid"][a] & z["valid"][b]
        aligned = valid & (abs(z["start"][a] - z["start"][b]) < 1e-5)
        data = {
            "possible": len(a),
            "valid": int(valid.sum()),
            "used": int(aligned.sum()),
        }
        a, b = a[aligned], b[aligned]
        key = seeds[a]
        data["hands"] = len(set(key))
        if axis == "event":
            for name, v in values.items():
                residual = np.median(v[:, -3:], axis=2).mean(1)
                margin = residual[a] - residual[b]
                data[name] = {
                    "ordered": int((margin > 1e-6).sum()),
                    "ties": int((abs(margin) <= 1e-6).sum()),
                    "median_gap": float(np.median(margin)),
                }
        else:
            errors = {k: np.abs(v[a] - v[b]).mean((1, 2)) for k, v in values.items()}
            data["mae"] = {k: float(v.mean()) for k, v in errors.items()}
            data["differences"] = {
                k: ci(errors["local"] - v, key)
                for k, v in errors.items()
                if k != "local"
            }
            for name, m in (
                ("tilt", np.linalg.norm(aux[:, :, :2], axis=-1)),
                ("instability", aux[:, :, 2]),
                ("center", z["x"][:, :, 30].astype(float)),
            ):
                score = m.mean(1)
                d = score[a] - score[b]
                data[name] = {
                    **ci(d, key),
                    "positive": int((d > 1e-6).sum()),
                    "ref": float(score[b].mean()),
                    "changed": float(score[a].mean()),
                }
        out[axis] = data
    return out


def study():
    import banco378
    import banco384
    import banco390
    from perfiles366 import get

    seen = set()
    for tag in ("oldExamen", "oldReplica", "examen", "replica"):
        rr = get(tag)[0] if tag.startswith("old") else banco378.read(tag)
        seen.update(r["seed"] for r in rr)
    assert len(seen) == 100
    report = {}
    for label, bank, tags, axes in [
        ("384", banco384, ("examen", "replica"), ("light", "event")),
        ("384stress", banco384, ("estres",), ("event",)),
        ("390", banco390, ("examen", "replica"), ("light", "motion", "codec", "event")),
    ]:
        rr = bank.read(*tags)
        hands = {r["seed"] for r in rr}
        assert not hands & seen
        seen.update(hands)
        profiles = [bank.profiles(k) for k in tags]
        z = {k: np.concatenate([p[k] for p in profiles]) for k in profiles[0]}
        assert len(rr) == len(z["valid"])
        report[label] = analysis(rr, z, axes)
    return report


if __name__ == "__main__":
    report = study()
    (HERE / "Estudio399.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    for name, r in report.items():
        print(name, r["event"])
        for k in ("light", "motion", "codec"):
            if k in r:
                print(k, r[k]["used"], r[k]["mae"], r[k]["instability"])
