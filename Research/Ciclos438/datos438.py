"""Solo observaciones en la entrada. Las identidades son exclusivas del muestreo."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Z6 = HERE.parents[1] / "build/ciclos432"
Z7 = HERE.parents[1] / "build/ciclos438"
BANKS = (400, 418, 424, 430)
SELECT = (0, 3, 4, 5)
FIELDS = [
    "median",
    "before",
    "anchored",
    "p8",
    "event",
    "weakEvent",
    "double",
    "gap8",
    "gapEnd",
    "gapSD",
    "anchorSD",
    "zoneVote",
    "zoneSD",
    "zoneFloor",
    "spread",
    "slopeEnd",
    "near",
    "nearTime",
    "clockEffect",
    "Plong",
]


def clocks(previous, old, specialist):
    b = previous.get("conjunto", previous)
    prior = (old or {}).get("t") or b["before"]
    delta = max(-0.55, min(0.55, specialist["before"] - prior))
    alt = prior + 0.75 * delta
    if not 0 < alt < 8:
        alt = prior
    return prior, alt


def features(x, previous, baseline, specialists):
    fields = np.array(
        [[p.get("conjunto", p)[k] for k in FIELDS] for p in previous], dtype=np.float32
    )
    assert x.shape == (len(fields), 38, 124) and fields.shape[1] == 20
    timing = np.asarray(
        [
            clocks(p, o, h)
            for p, o, h in zip(previous, baseline, specialists, strict=True)
        ],
        dtype="f",
    )
    fields = np.column_stack((fields, timing))
    out = np.concatenate(
        (x, np.broadcast_to(fields[:, None, :], (len(x), 38, len(FIELDS) + 2))), axis=2
    ).astype("f")
    assert np.isfinite(out).all()
    return out


def export():
    x = np.load(Z6 / "screen.npy", mmap_mode="r")
    red = list(map(json.loads, (Z6 / "red.jsonl").open()))
    assert len(red) == len(x) == 5760
    baseline = [json.loads(line)[4]["final"] for line in (Z6 / "dev.jsonl").open()]
    specialists = list(map(json.loads, (Z6 / "reloj435.jsonl").open()))
    subsets = {"entrena": [], "verifica": []}
    hands = set()
    for bank, (n, k) in enumerate(zip(BANKS, SELECT, strict=True)):
        root = HERE.parent / f"Ciclos{n - 4}"
        with (root / f"Evaluacion{n}.csv").open() as f:
            rr = list(csv.DictReader(f))
        assert len(rr) == 960
        pairs = json.loads((root / f"Pixeles{n}b.json").read_text())["pairs"]
        lost = {
            p[key]: int(p["sameThroughT90"])
            for p in pairs
            for key in ["key", "control"]
        }
        mate = {
            p[a]: p[b]
            for p in pairs
            for a, b in [("key", "control"), ("control", "key")]
        }
        seeds = sorted({int(r["seed"]) for r in rr})
        assert len(seeds) == 48 and not hands.intersection(seeds)
        hands.update(seeds)
        for i, r in enumerate(rr):
            j = k * 960 + i
            b = red[j]["conjunto"]
            assert (
                abs(float(b["median"]) - float(r["conjunto_median"])) < 1e-4
                if "conjunto_median" in r and n == 430
                else True
            )
            split = (
                "verifica" if seeds.index(int(r["seed"])) // 4 in (2, 9) else "entrena"
            )
            subsets[split].append(
                (j, bank, r, lost.get(r["key"], 0), mate.get(r["key"]))
            )
    data = {}
    for name, part in subsets.items():
        ids = np.array([w[0] for w in part])
        lookup = {r["key"]: i for i, (_, _, r, _, _) in enumerate(part)}
        assert len(lookup) == len(ids)
        y = np.array(
            [
                [
                    b,
                    float(r["T"] or 0),
                    r["case"] == "detenida",
                    int(r["valid"]),
                    v,
                    lookup[s] if s else -1,
                    r["family"] == "doble",
                    float(r["limit"] or 0),
                    r["crf"] == "28",
                ]
                for _, b, r, v, s in part
            ],
            dtype="f",
        )
        valid = y[:, 5] >= 0
        mates = y[valid, 5].astype(int)
        assert (
            np.array_equal(y[mates, 5], np.where(valid)[0])
            and (y[mates, 0] == y[valid, 0]).all()
        )
        assert np.all((y[valid, 1] > 0) != (y[mates, 1] > 0))
        data[name + "_x"] = features(
            x[ids],
            [red[j] for j in ids],
            [baseline[j] for j in ids],
            [specialists[j] for j in ids],
        )
        data[name + "_label"] = y
    f = Z7 / "nube/banco438.npz"
    np.savez_compressed(f, **data)
    card = {
        "source": sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": {},
        "input": sha256(f.read_bytes()).hexdigest(),
        "hashes": {k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        "n": len(subsets["entrena"]),
        "v": len(subsets["verifica"]),
        "hands": len(hands),
        "banks": BANKS,
    }
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
    print(card["n"], card["v"])


if __name__ == "__main__":
    export()
