"""Comparación pareada de ventanas, localización y signos. Solo requiere NumPy."""

import csv
import json
from itertools import product
from pathlib import Path

import numpy as np

from intercambio439 import REGIONS

HERE = Path(__file__).resolve().parent
FILE = HERE / "Intercambios439.csv"
EPS = 1e-8
RATES = (0, 18, 28)


def read():
    with FILE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 96 * 4 * 3 * 2
    data = {}
    for r in rows:
        key = (r["bank"], int(r["seed"]), r["family"], r["light"], int(r["motion"]))
        arm = (int(r["offset"]), int(r["crf"]))
        assert arm not in data.setdefault(key, {})
        data[key][arm] = r
        assert abs(float(r["total"]) - float(r["local"]) - float(r["external"])) < EPS
    assert len(data) == 384
    for key, scene in data.items():
        assert set(scene) == set(product((0, 1), RATES))
        for u in ("goal", "family", "limit", "glove", "light", "motion", "contrast"):
            assert len({v[u] for v in scene.values()}) == 1
        for t in (0, 1):
            for name in REGIONS:
                assert len({scene[t, c][name + "_n"] for c in RATES}) == 1
            for c in (18, 28):
                assert scene[t, c]["control"] == scene[0, c]["control"]
                assert scene[t, c]["arrival"] == scene[0, c]["arrival"]
                assert scene[t, c]["fp"] == scene[0, c]["fp"]
    return data


def signs(arr):
    positive = arr > EPS
    negative = arr < -EPS
    return {
        "positive": int(positive.sum()),
        "negative": int(negative.sum()),
        "tie": int((~positive & ~negative).sum()),
    }


def measures(data, t):
    def stack(k):
        return np.array(
            [[float(scene[t, c][k]) for scene in data.values()] for c in RATES]
        )

    weight = np.stack([stack(k + "_L1") for k in REGIONS])
    size = np.stack([stack(k + "_n") for k in REGIONS])
    changed = np.stack([stack(k + "_changed") for k in REGIONS])
    total = stack("total")
    local = stack("local")
    ext = stack("external")
    result = {}
    for i, c in enumerate(RATES):
        scores = {}
        for j, k in enumerate(REGIONS):
            scores[k] = {
                "shareL1": float(weight[j, i].sum() / weight[:, i].sum()),
                "meanDelta": float(weight[j, i].sum() / size[j, i].sum() / 3)
                if size[j, i].sum()
                else None,
                "areaShare": float(size[j, i].sum() / size[:, i].sum()),
                "fractionDifferent": float(changed[j, i].sum() / size[j, i].sum())
                if size[j, i].sum()
                else None,
            }
        missing = stack("framesFoot")[i] == 0
        any_delta = stack("frames")[i] > 0
        result[str(c)] = {
            "n": total.shape[1],
            "regions": scores,
            "shareL1Foot": sum(scores[k]["shareL1"] for k in REGIONS[:2]),
            "meanFootMedian": float(np.median(stack("meanFoot")[i])),
            "meanOutsideMedian": float(np.median(stack("meanOutside")[i])),
            "identicalFoot": int(missing.sum()),
            "onlyOutside": int((missing & any_delta).sum()),
            "identical": int((~any_delta).sum()),
            "foot": signs(local[i]),
            "total": signs(total[i]),
            "outside": signs(ext[i]),
            "outsideDominates": int((abs(ext[i]) > abs(local[i]) + EPS).sum()),
            "outsideFlips": int(((local[i] > EPS) & (total[i] < -EPS)).sum()),
            "flippedFromRGB": int(((local[0] > EPS) & (local[i] < -EPS)).sum()),
            "footMedian": float(np.median(local[i])),
            "footDeviationFromRGB": float(np.median(abs(local[i] - local[0]))),
            "outsideAbsMedian": float(np.median(abs(ext[i]))),
        }
    return result


def paired(data):
    # Cada mano tiene dos cinéticas y dos combinaciones de luz y movimiento.
    # Conservar juntas todas sus observaciones y las dos ventanas.
    keys = sorted({(k[0], k[1]) for k in data})
    assert len(keys) == 96
    values = []
    for t in (0, 1):
        means = []
        for bank, seed in keys:
            scenes = [v for k, v in data.items() if k[:2] == (bank, seed)]
            assert len(scenes) == 4
            means.append(
                [
                    np.mean([float(q[t, c]["local"]) > EPS for q in scenes])
                    for c in RATES
                ]
            )
        values.append(means)
    x = np.array(values)
    strata = {}
    for i, (bank, seed) in enumerate(keys):
        goal = next(
            float(v[0, 0]["goal"]) for k, v in data.items() if k[:2] == (bank, seed)
        )
        band = int(goal >= 6) + int(goal >= 7) + int(goal >= 8)
        strata.setdefault((bank, band), []).append(i)
    assert len(strata) == 8 and all(len(v) == 12 for v in strata.values())
    rng = np.random.default_rng(440)
    index = np.hstack([rng.choice(g, size=(10000, len(g))) for g in strata.values()])

    def ci(d):
        return {
            "change": float(d.mean()),
            "limits": np.percentile(d[index].mean(1), [2.5, 97.5]).tolist(),
        }

    out = {}
    for t in (0, 1):
        out[f"rate28minus18_t{t}"] = ci(x[t, :, 2] - x[t, :, 1])
    for i, c in enumerate(RATES):
        out[f"laterMinusFirst_{c}"] = ci(x[1, :, i] - x[0, :, i])
    return out


def false_alarms(data):
    rows = []
    for scene in data.values():
        for c in RATES[1:]:
            r = scene[0, c]
            if r["fp"] != "1":
                continue
            rows.append(
                {
                    **{
                        k: r[k]
                        for k in (
                            "bank",
                            "seed",
                            "family",
                            "crf",
                            "control",
                            "arrival",
                            "answer",
                            "light",
                            "motion",
                            "limit",
                            "goal",
                        )
                    },
                    "timing": [
                        {
                            "offset": t,
                            "local": [float(scene[t, f]["local"]) for f in RATES],
                            "total": [float(scene[t, f]["total"]) for f in RATES],
                            "framesFoot": [
                                int(scene[t, f]["framesFoot"]) for f in RATES
                            ],
                        }
                        for t in (0, 1)
                    ],
                }
            )
    assert len(rows) == 5
    return rows


def main():
    data = read()
    groups = {
        "all": data,
        "436": {k: v for k, v in data.items() if k[0] == "436"},
        "436R": {k: v for k, v in data.items() if k[0] == "436R"},
        "slow": {k: v for k, v in data.items() if 6 <= float(v[0, 0]["goal"]) < 8},
        "near": {k: v for k, v in data.items() if 7.8 <= float(v[0, 0]["goal"]) <= 8.2},
        "closest": {k: v for k, v in data.items() if float(v[0, 0]["limit"]) >= 0.895},
        "narrow": {k: v for k, v in data.items() if float(v[0, 0]["contrast"]) < 2},
    }
    report = {
        "windows": {
            key: [measures(sub, t) for t in (0, 1)] for key, sub in groups.items()
        },
        "paired": paired(data),
        "falseAlarms": false_alarms(data),
    }
    (HERE / "Compresion440.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
    for t, window in enumerate(report["windows"]["all"]):
        for c, m in window.items():
            print(
                t,
                c,
                m["foot"],
                m["total"],
                m["identicalFoot"],
                round(m["shareL1Foot"], 3),
            )
    print(report["paired"])


if __name__ == "__main__":
    main()
