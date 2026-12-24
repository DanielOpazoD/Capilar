"""Perfiles espaciales sin etiquetas para la red óptica. 19 instantes por 29 áreas."""

import hashlib, json
from pathlib import Path
import numpy as np
from reposo463 import cells, axis, zones

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos468"
OLD = WORK.parent / "ciclos462"


def sample(z):
    out = np.zeros((19, 124), dtype="f")
    if z is None or "frames" not in z:
        return out
    ref = axis(z["rest"], z["anchor"])
    direction = ref[0] if ref is not None else np.array([0.0, 1.0])
    unit = np.array([direction[::-1] * [1, -1], direction])
    mid = np.array([(x, y) for y in range(-10, 11, 5) for x in range(-10, 11, 5)])
    kernel = np.array([(x, y) for y in range(-2, 3) for x in range(-2, 3)])
    grid = np.concatenate(((mid[:, None] + kernel) @ unit, zones(direction)[9:]))
    base, after = cells(
        z["rest"], z["frames"], z["anchor"], z["centers"], z["affine"], grid
    )
    ok = (
        z["valid"][:, None]
        & (base.min(1) > 12)
        & (after.min(2) > 12)
        & (base.max(1) < 248)
        & (after.max(2) < 248)
    )
    delta = np.log((after + 0.5) / (base + 0.5)).clip(-0.7, 0.7)
    rgba = np.concatenate((delta, ok[:, :, None]), 2) * ok[:, :, None]
    areas = np.concatenate(
        (rgba[:, :25], np.median(rgba[:, 25:].reshape(19, 4, 9, 4), axis=2)), axis=1
    )
    out[:, :116] = areas.reshape(19, -1)
    out[:, 116:120] = z["affine"].reshape(19, 4)
    out[:, 120:122] = (z["centers"] - z["anchor"]) / 10
    out[:, 122] = z["valid"]
    out[:, 123] = float(ref is not None)
    assert np.isfinite(out).all()
    return out


def historical(num, tag):
    d = OLD if num == 466 else OLD.parent / "ciclos456"
    rows = json.loads((d / f"{num}{tag}.json").read_text())
    assert len(rows) == 216
    for r in rows:
        with np.load(OLD / "local462" / (r["key"] + ".npz"), allow_pickle=False) as z:
            assert z["sha"].item() == r["sha"]
            x = sample(z)
        meta = json.loads((d / f"banco/meta/{r['seed']}.json").read_text())
        a = next(item for item in meta if item["key"] == r["key"])
        assert a["sha"] == r["sha"] and a["T"] == r["T"]
        y = a["recovery"]
        curve = np.zeros(19) if y is None else np.array(y)[15:300:15]
        yield (
            x,
            [
                r["T"] or 0,
                float(r["case"] == "detenida"),
                float(x[:, 122].sum() >= 8),
                r["seed"] % 5,
                *curve,
            ],
            r["seed"],
        )


def export():
    data = {"entrena": [], "verifica": []}
    seeds = {k: set() for k in data}
    for num in (460, 466):
        for tag in ("examen", "replica"):
            for x, y, seed in historical(num, tag):
                key = "verifica" if seed % 6 == 0 else "entrena"
                seeds[key].add(seed)
                data[key].append((x, y))
    assert (
        not seeds["entrena"] & seeds["verifica"] and sum(map(len, seeds.values())) == 96
    )
    arrays = {
        k + "_" + label: np.asarray([a[i] for a in pairs], dtype="f")
        for k, pairs in data.items()
        for i, label in enumerate(["x", "label"])
    }
    target = WORK / "nube/banco471.npz"
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(target, **arrays)
    card = dict(
        n=len(data["entrena"]),
        v=len(data["verifica"]),
        seeds={k: sorted(v) for k, v in seeds.items()},
        input=hashlib.sha256(target.read_bytes()).hexdigest(),
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in arrays.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
