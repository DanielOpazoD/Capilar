"""Perfiles sintéticos históricos. El examen 179 se habilita solo tras el sello."""

from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build"
W = BUILD / "ciclos174"
AXIS = 0.50 + 0.25 * np.arange(38)
CENTER = AXIS - 0.125
TAGS = {"173": "", "deriva": "Deriva", "estres": "Estres"}


def read(p):
    return json.loads(p.read_text())


def write(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, allow_nan=False) + "\n")


def profiles(k):
    assert k in [149, 155, 161, 167, 179]
    rows = []
    blocks = []
    for name, suffix in TAGS.items():
        if k == 179:
            from sello178 import verify

            verify()
            path = W / "banco" / name
            rr = read(path / "Lecturas.json")
            a = np.load(path / "x.npy")[:, :, 178:]
        else:
            path = ROOT.parent / f"Ciclos{k - 5}" / f"r{k}"
            rr = read(path / f"Lecturas{suffix}.json")
            tag = str(k) if not suffix else name
            folder = BUILD / f"ciclos{k - 5}"
            a = np.load(folder / "observaciones" / f"{tag}.npy")[:, :, 96:]
            keys = read(folder / tag / "registros.json")
            assert [r["key"] for r in rr] == [r["key"] for r in keys]
        tracked = [r for r in rr if r["idx"] is not None]
        assert len(a) == len(tracked) and all(
            r["idx"] == i for i, r in enumerate(tracked)
        )
        for r in rr:
            r["bank"] = name
            if k == 155:
                r["prior154"] = r["event"]
            if k == 149:
                r["prior154"] = None
        rows.extend(rr)
        blocks.append(a)
    assert len(rows) == 1920 and len({r["seed"] for r in rows}) == 240
    x = np.zeros((sum(map(len, blocks)), 38, 244), "f")
    x[:, :, 178:] = np.concatenate(blocks, 0)
    assert np.isfinite(x).all()
    return rows, x


def tracked(rows):
    return [r for r in rows if r["idx"] is not None]


def labels(rr):
    t = np.array([r["T"] or np.inf for r in rr])
    return np.searchsorted(AXIS, t), t


if __name__ == "__main__":
    hands = set()
    for k in [149, 155, 161, 167]:
        rr, x = profiles(k)
        s = set(r["seed"] for r in rr)
        assert not hands & s
        hands |= s
        print(k, len(x), len(s), len(tracked(rr)))
