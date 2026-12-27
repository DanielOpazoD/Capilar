"""Transformación de perfiles observados. Solo el desarrollo cuenta con etiquetas y parejas."""

import json
from collections import Counter
from pathlib import Path
from time import monotonic, sleep

import numpy as np
from atlas181 import detail
from datos186 import transform

from generar import FOLDER, ROOT, SEEDS, core, plan

HERE = Path(__file__).resolve().parent


def fichas():
    rows = []
    deadline = monotonic() + 1200
    for s in SEEDS:
        file = FOLDER / f"{s}.json"
        while not file.is_file():
            if monotonic() > deadline:
                raise TimeoutError(s)
            sleep(2)
        m = core.read(file)
        assert len(m) == 4
        for j, r in enumerate(m):
            target = plan(s)[-1][j // 2]
            assert r["seed"] == s and r["group"] == j // 2 and r["slot"] == j
            assert r["T"] == (None if j % 2 else target)
            assert r["paired82"] == m[j ^ 1]["key"]
            assert r["arm90"] == core.ARMS[plan(s)[3]]
            assert core.digest(FOLDER / "clips" / (r["key"] + ".mp4")) == r["sha"]
            for name in (
                "arm90",
                "camera81",
                "exposure81",
                "tissue81",
                "start",
                "xy",
                "law",
                "crf",
                "glove",
                "amplitude",
                "condition",
            ):
                assert r[name] == m[0][name]
        rows.extend(m)
    assert len({r["key"] for r in rows}) == len(rows)
    return rows


def main():
    rows = fichas()
    core.atomic(ROOT / "Manifiesto.json", rows)
    deadline = monotonic() + 600
    raw = []
    valid = []
    for r in rows:
        path = ROOT / "raw" / (r["key"] + ".npz")
        while not path.exists():
            if monotonic() > deadline:
                raise TimeoutError(r["key"])
            sleep(1)
        with np.load(path) as f:
            assert f["digest"].item() == r["sha"]
            if not f["x"].size:
                continue
            assert f["x"].shape == (39, 150, 4)
            raw.append(f["x"])
            valid.append(r)
    index = {r["key"]: i for i, r in enumerate(valid)}
    x = np.concatenate(
        [transform(detail(np.stack(raw[i : i + 32]))) for i in range(0, len(raw), 32)]
    )
    assert x.shape == (len(valid), 38, 92) and np.isfinite(x).all()
    y = np.asarray(
        [
            [
                float(r["T"] is not None),
                r["T"] or -1,
                index.get(r["paired82"], -1) if r["T"] else -1,
            ]
            for r in valid
        ],
        "f",
    )
    keys = np.asarray([r["key"] for r in valid])
    seed = np.array([r["seed"] for r in valid])
    group = np.array([r["group"] for r in valid])
    pairs = y[:, 2] >= 0
    idx = y[pairs, 2].astype(int)
    assert np.all(y[idx, 0] == 0) and np.all(y[pairs, 0] == 1)
    assert np.array_equal(group[pairs], group[idx]) and np.array_equal(
        seed[pairs], seed[idx]
    )
    reports = {}
    for g in (0, 1):
        sel = group == g
        pos = sel & (y[:, 0] == 1)
        cells = Counter(
            (r["camera81"], r["arm90"], r["tissue81"] > 1)
            for r in rows
            if r["group"] == g and r["T"]
        )
        assert len(cells) == 16 and set(cells.values()) == {9}
        durations = [r["T"] for r in rows if r["group"] == g and r["T"]]
        hist = np.histogram(durations, bins=9, range=(6, 8) if not g else (4, 9))[
            0
        ].tolist()
        assert hist == [16] * 9
        reports[g] = {
            "hands": len(set(seed[sel])),
            "profiles": int(sel.sum()),
            "positive": int(pos.sum()),
            "paired": int((pairs & sel).sum()),
            "missing": int(len(rows) // 2 - sel.sum()),
            "plannedHist": hist,
            "min": min(durations),
            "max": max(durations),
        }
    temp = ROOT / "perfiles.tmp.npz"
    np.savez(temp, x=x, y=y, keys=keys, seed=seed, group=group)
    temp.replace(ROOT / "perfiles.npz")
    report = {
        "total": len(rows),
        "tracked": len(valid),
        "groups": reports,
        "sha256": core.digest(ROOT / "perfiles.npz"),
    }
    (HERE / "Perfiles.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    main()
