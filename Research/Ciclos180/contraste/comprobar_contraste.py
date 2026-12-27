"""Comprobar el manifiesto sin lectores, ni ajuste ni puntuación de las tomas."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "build/ciclos180/contraste"


def read(p):
    return json.loads(p.read_text())


def verify(rows):
    assert len(rows) == 192
    lookup = {r["key"]: r for r in rows}
    assert len(lookup) == 192
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["seed"]].append(r)
    assert set(grouped) == set(range(9100001, 9100049))
    cells = Counter()
    for seed, hand in grouped.items():
        assert len(hand) == 4
        ref = hand[0]
        assert 6 <= ref["target"] < 8
        cells[ref["arm90"], ref["camera81"], int(3 * (ref["target"] - 6))] += 1
        for j, r in enumerate(hand):
            assert r["seed"] == seed and r["slot"] == j
            assert r["T"] == (None if j % 2 else ref["target"])
            assert r["multiplicador"] == r["tissue81"] == (3.25 if j > 1 else 1.0)
            assert r["exposure81"] == 1.0
            assert r["paired82"] == hand[j ^ 1]["key"]
            assert r["contrastPair"] == hand[j ^ 2]["key"]
            assert all(
                r[k] == ref[k]
                for k in [
                    "arm90",
                    "camera81",
                    "target",
                    "start",
                    "pressure",
                    "pre",
                    "law",
                    "xy",
                    "fps",
                    "crf",
                    "auto",
                    "glove",
                    "fingers",
                    "condition",
                    "rate",
                    "amplitude",
                    "atten",
                    "release",
                ]
            )
            ignore = {
                "sha",
                "key",
                "tissue81",
                "multiplicador",
                "slot",
                "contrastPair",
                "paired82",
                "profile",
            }
            assert all(v == hand[j ^ 2][k] for k, v in r.items() if k not in ignore)
            assert r["sha"] != hand[j ^ 2]["sha"]
    assert set(cells.values()) == {1} and len(cells) == 48
    return {
        "hands": len(grouped),
        "total": len(rows),
        "profiles": sum(r["profile"] for r in rows),
        "uniqueVideos": len({r["sha"] for r in rows}),
        "positive": sum(r["T"] is not None for r in rows),
        "conditions": dict(Counter(r["arm90"] for r in rows[::4])),
        "camera": dict(Counter(r["camera81"] for r in rows[::4])),
        "gloves": sum(r["glove"] for r in rows[::4]),
    }


def files(rows):
    from hashlib import sha256

    import integridad168 as hist
    import numpy as np

    assert read(WORK / "Manifiesto.json") == rows
    seen = hist.history()
    assert list(map(len, seen)) == [8442, 63917, 63910]
    for n in (168, 174):
        base = WORK.parents[1] / f"ciclos{n}"
        if n == 174:
            base = base / "banco"
        for tag, groups in [
            ("173", ["prueba", "testigo"]),
            ("estres", ["reto"]),
            ("deriva", ["reto"]),
        ]:
            for group in groups:
                path = base / tag / (group + ".json")
                assert (
                    sha256(path.read_bytes()).hexdigest()
                    == read(path.parent / "ready.json")["sha256"][path.name]
                )
                for r in read(path):
                    for s, k in zip(seen, ("seed", "key", "sha"), strict=True):
                        s.add(r[k])
    assert list(map(len, seen)) == [8922, 67757, 67749]
    for r in rows:
        assert all(
            r[k] not in s for s, k in zip(seen, ("seed", "key", "sha"), strict=True)
        )
        mp4 = WORK / "reto/clips" / f"{r['key']}.mp4"
        assert sha256(mp4.read_bytes()).hexdigest() == r["sha"]
        with np.load(WORK / "raw" / f"{r['key']}.npz", allow_pickle=False) as f:
            assert set(f.files) == {"digest", "x", "start"}
            assert f["digest"].item() == r["sha"] and np.isfinite(f["x"]).all()
            assert f["x"].shape == ((39, 150, 4) if r["profile"] else (0,))
    print("Manos, claves y huellas históricas hasta 179", list(map(len, seen)))


def curves(rows):
    import numpy as np

    import generar_contraste as engine

    engine.init()
    covered = 0
    for seed in engine.SEEDS:
        states = list(engine.series("reto", seed))
        group = [r for r in rows if r["seed"] == seed]
        y = []
        for rec, (r, h, *_) in zip(group, states, strict=True):
            assert (r["key"], r["goal"], r["start"], r["tissue81"]) == (
                rec["key"],
                rec["T"],
                rec["start"],
                rec["tissue81"],
            )
            # El multiplicador se aplica únicamente en la composición RGB.
            t = np.arange(-round(r["start"] * 30), 301) / 30
            zones, _, _, deficit, _ = engine.BASE.sim.fields(h, r, t)
            assert zones.shape == (len(t), 13)
            if rec["T"] is None:
                assert float(deficit.min()) > 0.1
            else:
                ix = np.flatnonzero(deficit <= 0.1 + 1e-10)[0]
                assert abs(t[ix] - rec["T"]) <= 1 / 30 + 1e-6
            y.append((zones, deficit))
        for i in range(2):
            for j in range(2):
                np.testing.assert_array_equal(y[i][j], y[i + 2][j])
            covered += 1
    print("Pares con trayectorias latentes idénticas en las 13 zonas", covered)


if __name__ == "__main__":
    assert __debug__
    rows = read(HERE / "Manifiesto.json")
    print(verify(rows))
    if "--archivos" in sys.argv:
        files(rows)

    if "--curvas" in sys.argv:
        curves(rows)
