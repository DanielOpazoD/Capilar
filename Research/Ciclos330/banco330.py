"""Datos anteriores al cierre. Ningún fotograma ni identificador sale con las matrices."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parents[1] / "build/ciclos324"
DEST = OLD.parent / "ciclos330/nube"
SPLIT = {
    "entrena": (
        "frontera299",
        "frontera305",
        "examen305",
        "Jestres",
        "Lderiva",
        "frontera",
        "codec",
    ),
    "verifica": ("frontera311",),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def historical(name):
    rows = json.loads((OLD / "resultados" / (name + ".json")).read_text())
    if name in ("examen", "frontera", "codec"):
        path = (
            OLD
            / ("codec" if name == "codec" else "lectura/" + name)
            / "entradas/Aestres.npz"
        )
        orig = json.loads(path.with_suffix(".json").read_text())
        assert all(
            o["key"] == r["key"] and o["T"] == r["T"]
            for o, r in zip(orig, rows, strict=True)
        )
        ids = [r["index"] if r["index"] is not None else -1 for r in orig]
    else:
        key = (
            name[:-3]
            if name in ("examen323", "confirmacion323", "frontera323")
            else name
        )
        path = OLD / "archivo" / (key + ".npz")
        with np.load(path, allow_pickle=False) as f:
            assert [r["key"] for r in rows] == f["keys"].tolist()
            ids = f["indices"].tolist()
    with np.load(path, allow_pickle=False) as f:
        a = {
            k: f[k]
            for k in (
                "profile",
                "geom",
                "available",
                "t",
                "late",
                "width",
                "low",
                "oldlow",
                "stop",
                "admitted",
                "veto",
                "start",
            )
        }
    assert sorted(i for i in ids if i >= 0) == list(range(len(a["t"])))
    return rows, a, ids


def supplement(name, offset):
    rows, a, ids = historical(name)
    x = a["profile"]
    y = np.zeros((len(x), 53), dtype="f")
    y[:, 44:52] = -1
    for r, i in zip(rows, ids, strict=True):
        if i < 0:
            continue
        v = r["T"]
        y[i, 0] = v is not None
        y[i, 1] = v if v is not None else -1
        scores = r["sensors"]
        # Usar las equivocaciones anteriores como objetivo de entrenamiento, nunca como entrada.
        if v is None:
            y[i, 52] = max(
                float(bool(r["328"])), max(0.0, (scores.get("p", 0) - 0.6) * 2.5)
            )
        elif r["328"] and (
            abs(r["328"]["t90"] - v) >= 0.5 or (v >= 8) != (r["328"]["t90"] >= 8)
        ):
            y[i, 52] = 0.5
    if name not in ("codec", "Lderiva"):
        for j in range(0, len(rows), 8):
            ix = np.array(ids[j : j + 8])
            if (ix < 0).any():
                continue
            assert len({r["seed"] for r in rows[j : j + 8]}) == 1
            assert (
                np.array_equal(y[ix, 0], np.tile([1, 0], 4))
                and np.ptp(y[ix[::2], 1]) < 0.001
            )
            y[ix[0], 44:52] = offset + ix
    return np.tile(x, (1, 1, 2)), y, {int(r["seed"]) for r in rows}


def main():
    prior = json.loads((ROOT.parent / "Ciclos324/nube/matrices.json").read_text())
    with np.load(OLD / "nube/banco324.npz", allow_pickle=False) as f:
        data = dict(f)
    assert all(sha(x.tobytes()) == prior["hashes"][k] for k, x in data.items())
    meta = {
        "previous": prior["input"],
        "source": sha(Path(__file__).read_bytes()),
        "twins": prior["twins"],
        "groups": {},
    }
    seen = set()
    for group, names in SPLIT.items():
        xx = [data[group + "_x"]]
        yy = [np.pad(data[group + "_label"], ((0, 0), (0, 1)))]
        for name in names:
            x, y, h = supplement(name, sum(map(len, yy)))
            assert not h & seen and max(h) < 27700001
            seen.update(h)
            xx.append(x)
            yy.append(y)
            meta["groups"][name] = {
                "split": group,
                "profiles": len(y),
                "hands": len(h),
                "hard": int((y[:, 52] > 0).sum()),
                "octets": int((y[:, 44] >= 0).sum()),
            }
        data[group + "_x"] = np.concatenate(xx)
        data[group + "_label"] = np.concatenate(yy)
    assert all(np.isfinite(v).all() for v in data.values())
    meta.update(
        hashes={k: sha(v.tobytes()) for k, v in data.items()},
        shapes={k: v.shape for k, v in data.items()},
    )
    dst = DEST / "banco330.npz"
    with dst.open("xb") as out:
        np.savez_compressed(out, **data)
    meta["input"] = sha(dst.read_bytes())
    (ROOT / "nube/matrices.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(meta["shapes"], meta["groups"])


if __name__ == "__main__":
    main()
