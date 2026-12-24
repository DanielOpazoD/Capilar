"""Señales y contradicciones sin identificar la escena ni usar el desenlace al inferir."""

from hashlib import sha256
import json
import numpy as np
from rutas502 import WORK, HERE


def feature(r, x):
    if x.shape != (19, 372):
        raise ValueError("Entrada incompatible")

    def vals(key, fields):
        return [r[key].get(field) for field in fields.split()]

    def at(key, field, i):
        seq = r[key].get(field)
        return seq[i] if seq and len(seq) > i else None

    fixed = [
        r["opt"],
        r["gap8"],
        r["gapEnd"],
        r["slopeEnd"],
        *vals("clock", "event point late end"),
        *vals("boundary", "event point late end"),
        *vals("dual", "event late point eventSD lateSD"),
        *vals("local", "gain amplitude uncertainty end"),
        *vals("tissue", "agreement uncertainty deficit raw8 span drop"),
        *vals("stability", "coverage end"),
        *vals("trajectory", "score"),
        *vals("surface", "support"),
        float(r["tracked"]),
    ]
    assert len(fixed) == 32
    mat = []
    for i in range(19):
        u = at("local", "curve", i)
        gain = r["local"].get("gain")
        a = u / gain if u is not None and gain else None
        b = at("occlusion", "observed", i)
        c = at("local", "prior", i)
        pred = [
            1 - at(k, "recovery", i * 2 if k != "long" else i)
            for k in ("clock", "boundary", "long")
        ]
        avg = sum(pred) / 3
        obs = [a, b, c]
        dynamic = [
            *obs,
            *[float(v is not None) for v in obs],
            *pred,
            *[v - avg if v is not None else None for v in obs],
            at("local", "drift", i),
            abs(a - b) if a is not None and b is not None else None,
            float((a > 0.10) != (avg > 0.10)) if a is not None else None,
            float((i + 1) * 0.5 - 8),
        ]
        mat.append([v if v is not None else -1.0 for v in fixed + dynamic])
    out = np.column_stack((x, np.asarray(mat, "f"))).astype("f")
    if out.shape != (19, 420) or not np.isfinite(out).all():
        raise ValueError("Señales inválidas")
    return out


def export():
    from politica496 import decide

    dirs = [WORK.parent / f"ciclos{j}" for j in [486, 492]]
    sets = {"entrena": [], "verifica": []}
    seeds = {k: [] for k in sets}
    old = json.loads((dirs[1] / "historico.json").read_text())
    used = set()
    for base in dirs:
        for tag in ("desarrollo", "examen", "replica", "extra"):
            rows = (
                [r for r in old if r["tag"] == tag]
                if base == dirs[0]
                else json.loads((base / f"evidencia{tag}.json").read_text())["rows"]
            )
            with np.load(base / f"signals{tag}.npz", allow_pickle=False) as z:
                x = z["x"]
            assert len(rows) == len(x)
            for j in range(0, len(x), 9):
                g = rows[j : j + 9]
                seed = g[0]["seed"]
                assert 31041000 < seed < 31049000 and seed not in used
                used.add(seed)
                key = "verifica" if seed % 1000 % 5 == 0 else "entrena"
                fold = len(seeds[key]) % 4
                seeds[key].append(seed)
                meta = json.loads((base / f"banco/meta/{seed}.json").read_text())
                for i, (r, t) in enumerate(zip(g, meta, strict=True)):
                    assert (
                        r["key"] == t["key"]
                        and r["sha"] == t["sha"]
                        and r["seed"] == seed
                    )
                    assert r["case"] == ("llega", "detenida", "nula")[i // 3]
                    decide(r)
                    offset = r["origin"] - r["start"] if r["valid"] else 0.0
                    curve = np.interp(
                        (np.arange(38) * 0.25 + 0.5 + offset) * 30,
                        np.arange(301),
                        t["recovery"] or [0.0] * 301,
                    )
                    y = [r["T"] or 0, r["case"] == "detenida", r["valid"], fold, *curve]
                    sets[key].append((feature(r, x[j + i]), y))
    assert len(used) == 224
    arrays = {
        key + "_" + suffix: np.asarray(v, dtype="f")
        for key, pairs in sets.items()
        for suffix, v in zip(("x", "label"), zip(*pairs), strict=True)
    }
    path = WORK / "nube/banco500.npz"
    np.savez_compressed(path, **arrays)
    card = dict(
        n=len(sets["entrena"]),
        v=len(sets["verifica"]),
        seeds=seeds,
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in arrays.items()},
        input=sha256(path.read_bytes()).hexdigest(),
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"], card["input"])


if __name__ == "__main__":
    export()
