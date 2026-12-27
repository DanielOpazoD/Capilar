"""Perfiles sintéticos emparejados para estimar pérdida de información."""

import hashlib, json
from pathlib import Path
import numpy as np
from datos458 import deviation

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos462"
OLD = WORK.parent / "ciclos456"


def ambiguity(a, b):
    # Señal cromática al final entre dos escenarios de la misma mano.
    sep = np.abs(a[..., 30:, 6] - b[..., 30:, 6]).mean(-1)
    return np.exp(-sep / 0.04)


def export():
    from lector460 import verify

    verify()
    previous = HERE.parent / "Ciclos456"
    src = OLD / "nube/banco458.npz"
    assert (
        hashlib.sha256(src.read_bytes()).hexdigest()
        == json.loads((previous / "nube/matrices.json").read_text())["input"]
    )
    archive = {}
    pairs = json.loads((previous / "Colisiones460.json").read_text())["pairs"]
    erased = {
        p[k]: float(p["firstFrame"] is None) for p in pairs for k in ("key", "control")
    }
    assert len(erased) == 288
    history = []
    for tag in ["examen", "replica"]:
        rs = json.loads((OLD / f"460{tag}.json").read_text())
        xx = np.load(OLD / f"460{tag}.npy")
        for i in range(0, len(rs), 9):
            seed = rs[i]["seed"]
            meta = json.loads((OLD / f"banco/meta/{seed}.json").read_text())
            assert [r["key"] for r in meta] == [r["key"] for r in rs[i : i + 9]]
            history.append((seed, rs[i : i + 9], xx[i : i + 9], meta))
    seeds = [s[0] for s in history]
    assert len(set(seeds)) == len(seeds) == 48
    with np.load(src, allow_pickle=False) as f:
        for prefix in ("entrena", "verifica"):
            x, y = f[prefix + "_x"], f[prefix + "_label"]
            start = len(y)
            y[:, 7] = -1
            app = []
            labels = []
            for seed, rs, xx, meta in history:
                if (seed % 4 == 0) != (prefix == "verifica"):
                    continue
                offset = start + len(labels)
                for i, (r, a) in enumerate(zip(rs, meta, strict=True)):
                    j = i - i % 3
                    assert a["sha"] == r["sha"] and meta[j]["feed"] == a["feed"]
                    curve = a["recovery"]
                    z = (
                        [0.0] * 38
                        if curve is None
                        else np.interp(
                            0.5 + np.arange(38) / 4, np.arange(301) / 30, curve
                        ).tolist()
                    )
                    ok = r["valid"] and rs[j]["valid"]
                    labels.append(
                        [
                            5,
                            r["T"] or 0,
                            int(r["case"] == "detenida"),
                            r["valid"],
                            deviation(xx[i], xx[j]) if ok else -1,
                            erased.get(r["key"], -1),
                            offset + j if ok else -1,
                            -1,
                            int(r["crf"] == 28),
                            *z,
                        ]
                    )
                    app.append(xx[i])
            x = np.concatenate((x, np.array(app, dtype="f")))
            y = np.concatenate((y, np.array(labels, dtype="f")))
            blocks = np.flatnonzero(y[:, 0] >= 4).reshape(-1, 9)
            a, b = blocks[:, :3].flatten(), blocks[:, 3:6].flatten()
            assert (y[a, 1] > 0).all() and (y[b, 2] == 1).all()
            ok = (y[a, 3] > 0) & (y[b, 3] > 0)
            a, b = a[ok], b[ok]
            y[a, 7] = y[b, 7] = ambiguity(x[a], x[b])
            archive[prefix + "_x"] = x
            archive[prefix + "_label"] = y
    target = WORK / "nube/banco464.npz"
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(target, **archive)
    card = dict(
        input=hashlib.sha256(target.read_bytes()).hexdigest(),
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in archive.items()},
        n=len(archive["entrena_x"]),
        v=len(archive["verifica_x"]),
        banks=[400, 418, 424, 430, 454, 460],
        hands=304,
        seeds460=seeds,
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
