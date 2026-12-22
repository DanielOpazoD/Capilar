"""Preguntar si la separación en rojo menos verde persiste a ambos lados del T90."""

import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from prefijos import CLOSE, get, write

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/ciclos282"
BLOCKS = ("before", "early", "late")
CHANNELS = ("diffuse", "core", "tissue", "shaft", "tissueMinusShaft")
TOL = 1e-8
LIMIT = 0.1


def windows(target, offset):
    """Retener dos ventanas previas y cuatro posteriores completas o abstenerse."""
    end = CLOSE + offset
    # textura71.windows omite los cuadros anteriores a 0,46 s.
    complete = (CLOSE > CLOSE[0]) & (end >= 0.25 - TOL)
    pre = np.flatnonzero(complete & (end <= target + TOL))
    post = np.flatnonzero((end - 0.25 >= target - TOL) & (end <= 10 + TOL))
    if len(pre) < 2:
        return "insufficientBefore", None
    if len(post) < 4:
        return "insufficientAfter", None
    return "ok", np.stack([pre[-2:], post[:2], post[2:4]])


def contrasts(raw, rgb):
    """Cada valor es la mediana del cruce menos la mediana de la detención."""
    assert raw.shape == (2, 39, 150, 4) and rgb.shape == (2, 38, 13, 3)

    def delta(v):
        assert np.isfinite(v).all()
        rg = v[..., 0].astype(float) - v[..., 1].astype(float)
        a, b = np.median(rg, axis=-1)
        return a - b

    x = raw[:, 1:, :, :3]
    tissue = delta(x[:, :, :127])
    shaft = delta(x[:, :, 135:])
    return {
        "diffuse": delta(rgb),
        "core": delta(x[:, :, :13]),
        "tissue": tissue,
        "shaft": shaft,
        "tissueMinusShaft": tissue - shaft,
    }


def direction(block):
    assert len(block) == 2
    if min(block) > LIMIT:
        return 1
    if max(block) < -LIMIT:
        return -1
    return 0


def measure(home, source):
    with source.open() as f:
        pairs = list(csv.DictReader(f))
    for group in sorted({r["group"] for r in pairs}):
        folder = home / "banco" / group
        labels = ("prueba", "testigo") if group == "173" else ("reto",)
        clips = [r for k in labels for r in get(folder / f"{k}.json")]
        index = {(r["seed"], r["index82"]): i for i, r in enumerate(clips)}
        assert len(index) == len(clips)
        with np.load(home / "banco" / "luz" / f"{group}.npz", allow_pickle=False) as f:
            assert f["keys"].tolist() == [r["key"] for r in clips]
            diffuse, valid = f["rgb"], f["valid"]
        for r in pairs:
            if r["group"] != group:
                continue
            seed, slot = int(r["seed"]), int(r["slot"])
            i = index[seed, slot]
            a, b = clips[i : i + 2]
            target = float(r["t90"])
            assert index[seed, slot + 1] == i + 1 and b["paired82"] == a["key"]
            assert (
                a["T"] == target
                and b["T"] is None
                and a["start"] == b["start"] == float(r["start"])
            )
            row = {
                "group": group,
                "seed": seed,
                "slot": slot,
                "t90": target,
                "maxOnGrid": float(r["maxOnGrid"]),
                "status": r["status"],
            }
            assert valid[i : i + 2].all() == (r["status"] != "sin perfil")
            if r["status"] != "ok":
                yield row
                continue
            origin = float(r["positiveOnset"])
            assert origin == float(r["controlOnset"])
            offset = origin - a["start"]
            row["status"], ids = windows(target, offset)
            if ids is not None:
                raw = []
                for clip in (a, b):
                    with np.load(
                        folder / "raw" / (clip["key"] + ".npz"), allow_pickle=False
                    ) as f:
                        assert (
                            f["digest"].item() == clip["sha"]
                            and float(f["start"]) == origin
                        )
                        raw.append(f["x"])
                data = contrasts(np.stack(raw), diffuse[i : i + 2])
                for block, j in zip(BLOCKS, ids, strict=True):
                    row[block] = dict(
                        end=(CLOSE[j] + offset - target).tolist(),
                        **{k: v[j].tolist() for k, v in data.items()},
                    )
            yield row


def median(values):
    return float(np.median(values)) if values else None


def metrics(rows, block, channel):
    same = reverse = only_observed = diffuse_positive = 0
    hands = defaultdict(list)
    signed = []
    for r in rows:
        sample = r[block][channel]
        latent = direction(r[block]["diffuse"])
        sign = direction(sample)
        signed.append(sign)
        hands[r["seed"]].append(float(np.mean(sample)))
        diffuse_positive += latent == 1
        same += latent != 0 and sign == latent
        reverse += latent != 0 and sign == -latent
        only_observed += latent == 0 and sign != 0
    assert sum(map(abs, signed)) == same + reverse + only_observed
    return {
        "medianSignedByHand": median([median(v) for v in hands.values()]),
        "positive": signed.count(1),
        "negative": signed.count(-1),
        "sameAsDiffuse": same,
        "oppositeToDiffuse": reverse,
        "onlyObserved": only_observed,
        "diffusePositive": diffuse_positive,
    }


def changes(rows, channel):
    """Comparaciones apareadas. Cada mano tiene el mismo peso al calcular el cambio."""
    hands = defaultdict(list)
    directions = Counter()
    for row in rows:
        before, early, late = [row[k][channel] for k in BLOCKS]
        directions[tuple(direction(v) for v in (before, early, late))] += 1
        hands[row["seed"]].append(float(np.mean(late) - np.mean(before)))
    hands_delta = [median(v) for v in hands.values()]
    return {
        "medianLateMinusBefore": median(hands_delta),
        "handsIncreasing": sum(x > 0 for x in hands_delta),
        "handsDecreasing": sum(x < 0 for x in hands_delta),
        "directions": {",".join(map(str, k)): n for k, n in sorted(directions.items())},
    }


def summary(rows):
    ok = [r for r in rows if r["status"] == "ok"]
    report = {
        "pairs": len(rows),
        "hands": len({r["seed"] for r in rows}),
        "status": dict(Counter(r["status"] for r in rows)),
        "comparableHands": len({r["seed"] for r in ok}),
    }
    for block in BLOCKS:
        report[block] = {key: metrics(ok, block, key) for key in CHANNELS}
    report["pairedChanges"] = {k: changes(ok, k) for k in CHANNELS}
    return report


def analyze(rows):
    slow = [r for r in rows if 6 <= r["t90"] < 8]
    close = [r for r in slow if 0.89 <= r["maxOnGrid"] < 0.90]
    return {"all": summary(rows), "slow": summary(slow), "slow89to90": summary(close)}


def main():
    assert __debug__
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    fields = ("group", "seed", "slot", "t90", "maxOnGrid", "status")
    cols = [(b, k, i) for b in BLOCKS for k in ("end", *CHANNELS) for i in (0, 1)]
    writer.writerow(["bank", *fields, *[f"{b}_{k}_{i}" for b, k, i in cols]])
    result = {}
    for bank, home, source, n in [
        ("primary", HOME, "Gemelos287.csv", 672),
        ("confirmation", HOME / "confirmacion", "GemelosConfirmacion.csv", 192),
    ]:
        rows = list(measure(home, HERE / source))
        assert len(rows) == len({(r["seed"], r["slot"]) for r in rows}) == n
        result[bank] = analyze(rows)
        for r in rows:
            writer.writerow(
                [
                    bank,
                    *[r[k] for k in fields],
                    *[r[b][k][i] if b in r else None for b, k, i in cols],
                ]
            )
    path = HERE / "Color.csv"
    if path.exists():
        assert path.read_text() == text.getvalue()
    else:
        path.write_text(text.getvalue())
    write(HERE / "Color.json", result)


if __name__ == "__main__":
    main()
