"""Separar las dos duraciones emparejadas antes de muestrear. Matrices sin datos personales."""

from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build"
W = BUILD / "ciclos192"
B = BUILD / "ciclos186"
H = ROOT.parent / "Ciclos186"
A = BUILD / "ciclos180"
DEV = (149, 155, 161, 167)


def read(p):
    return json.loads(p.read_text())


def write(p, v):
    p.write_text(json.dumps(v, indent=1, allow_nan=False, ensure_ascii=False) + "\n")


def selected(f):
    seed = f["seed"]
    y = f["y"]
    g = f["group"]
    chosen = []
    for s in sorted(set(seed)):
        idx = np.where(seed == s)[0]
        if len(idx) != 4:
            continue
        ids = sorted(idx, key=lambda j: (g[j], -float(y[j, 0])))
        if any(y[ids[i], 2] != ids[i + 1] for i in (0, 2)):
            continue
        assert [int(g[j]) for j in ids] == [0, 0, 1, 1]
        assert [y[j, 0] for j in ids] == [1, 0, 1, 0]
        assert 6 <= y[ids[0], 1] < 8 and 4 <= y[ids[2], 1] < 9
        chosen.extend(ids)
    return np.array(chosen, int)


def pack():
    out = {}
    with np.load(B / "banco189.npz") as f:
        for k in ["entrena", "verifica"]:
            out[k + "_x"] = f[k + "_x"]
            y = f[k + "_label"]
            out[k + "_label"] = np.column_stack([y, np.zeros(len(y), "f")])
    n = len(out["entrena_x"])
    with np.load(W / "continuo/perfiles.npz") as f:
        ii = selected(f)
        assert len(ii) >= 360 and len(set(f["keys"][ii])) == len(ii)
        s = set(f["seed"][ii].tolist())
        for k in (125, 131, 137, 143):
            with np.load(B / f"z{k}.npz") as z:
                assert s.isdisjoint(z["seed"].tolist())
        out["entrena_x"] = np.concatenate([out["entrena_x"], f["x"][ii].astype("f")])
        y = f["y"][ii].astype("f")
        y[::2, 2] = n + np.arange(1, len(ii), 2)
        y[1::2, 2] = -1
        out["entrena_label"] = np.concatenate(
            [out["entrena_label"], np.column_stack([y, f["group"][ii] + 1]).astype("f")]
        )
        report = dict(
            historical=n,
            selection=len(out["verifica_x"]),
            available=len(f["seed"]),
            completeHands=len(s),
            included=len(ii),
            arms={},
        )
        for j, name in enumerate(["estrecha", "amplia"]):
            t = y[2 * j :: 4, 1]
            report["arms"][name] = dict(
                min=float(t.min()),
                max=float(t.max()),
                bins4to9=np.histogram(t, np.arange(4, 10))[0].tolist(),
            )
    for v in out.values():
        assert np.isfinite(v).all() and v.dtype == np.float32
    np.savez(W / "banco195.npz", **out)
    write(ROOT / "Banco195.json", report)
    print(report)


if __name__ == "__main__":
    pack()
