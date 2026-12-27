"""Análisis externo del reloj temporal. No aplica el híbrido ni el selector de cámara."""

import csv
import json

import numpy as np

if __package__:
    from .generar import COUNT, END, GROUPS, HOME, ROOT, SHIFT, sha
else:
    from generar import COUNT, END, GROUPS, HOME, ROOT, SHIFT, sha

EPS = 1e-7


def rate(k, n):
    return k / n if n else None


def mean(seq):
    return float(np.mean(seq)) if seq else None


def records(meta, times, at):
    assert times.shape == at.shape == (len(meta),)
    assert np.isfinite(times).all() and np.isfinite(at).all()
    result = []
    for i, (r, t, a) in enumerate(zip(meta, times, at)):
        assert r["mode"] == GROUPS[i % 6] and r["scene"] == i // 6
        assert (t == a == -1) or (t > 0 and a >= 0)
        t, a = float(t), float(a)
        known = r["T"] is not None
        emits = t != -1
        early = bool(known and emits and a + EPS < r["T"])
        valid = emits and known and not early
        error = abs(t - r["T"]) if valid else None
        result.append(
            dict(
                **r,
                t90=t if emits else None,
                at=a if emits else None,
                emit=emits,
                early=early,
                valid=valid,
                fp=emits and not valid,
                error=error,
                hit=valid and error < 0.50,
            )
        )
    return result


def stats(rows):
    crossing = sum(r["T"] is not None for r in rows)
    controls = len(rows) - crossing
    announced = sum(r["emit"] for r in rows)
    fp = sum(r["fp"] for r in rows)
    early = sum(r["early"] for r in rows)
    valid = sum(r["valid"] for r in rows)
    hit = sum(r["hit"] for r in rows)
    return dict(
        total=len(rows),
        crossings=crossing,
        controls=controls,
        emitted=announced,
        abstained=len(rows) - announced,
        valid=valid,
        fp=fp,
        early=early,
        false_control=fp - early,
        hit=hit,
        precision=rate(hit, valid),
        mae=mean([r["error"] for r in rows if r["valid"]]),
        sensitivity=rate(valid, crossing),
        hitSensitivity=rate(hit, crossing),
        falseControlRate=rate(fp - early, controls),
        hitPerEmission=rate(hit, announced),
        falseScenes=len({r["scene"] for r in rows if r["fp"]}),
    )


def contrast(pairs, expected):
    valid = [(a, b) for a, b in pairs if a["valid"] and b["valid"]]
    if expected:
        assert all(abs(b["T"] - a["T"] - expected) < EPS for a, b in pairs)
    else:
        assert all(a["T"] == b["T"] for a, b in pairs)
    shift = [b["t90"] - a["t90"] for a, b in valid]
    residual = [abs(x - expected) for x in shift]
    within = sum(d <= 0.25 + EPS for d in residual)
    n = len(pairs)
    return dict(
        n=n,
        target=expected,
        bothEmit=sum(a["emit"] and b["emit"] for a, b in pairs),
        bothValid=len(valid),
        bothHit=sum(a["hit"] and b["hit"] for a, b in pairs),
        bothAbstain=sum(not a["emit"] and not b["emit"] for a, b in pairs),
        changedAdmission=sum(a["emit"] != b["emit"] for a, b in pairs),
        lostValidity=sum(a["valid"] and not b["valid"] for a, b in pairs),
        gainedValidity=sum(not a["valid"] and b["valid"] for a, b in pairs),
        meanShift=mean(shift),
        meanAbsoluteError=mean(residual),
        maxError=max(residual, default=None),
        within025=within,
        withinAmongValid=rate(within, len(valid)),
        withinAmongAll=rate(within, n),
        correctDirection=sum(d > EPS for d in shift) if expected else None,
        bothAccurateAndWithin=sum(
            a["hit"] and b["hit"] and d <= 0.25 + EPS
            for (a, b), d in zip(valid, residual)
        ),
    )


def continuation(pairs, out):
    preemit = 0
    prefixdiff = 0
    earliest = 0.0
    for a, b in pairs:
        assert (
            a["scene"] == b["scene"] and a["preBins"] == b["preBins"] and b["T"] is None
        )
        n = a["preBins"]
        if not n:
            continue
        left, right = [r["scene"] * 6 + r["slot"] for r in (a, b)]
        gap = float(np.max(np.abs(out[left, :, :n] - out[right, :, :n])))
        earliest = max(earliest, gap)
        announces = [r["emit"] and r["at"] <= END[n - 1] + EPS for r in (a, b)]
        preemit += int(any(announces))
        if announces[0] != announces[1] or (
            all(announces)
            and (abs(a["t90"] - b["t90"]) > 1e-5 or abs(a["at"] - b["at"]) > EPS)
        ):
            prefixdiff += 1
    return dict(
        n=len(pairs),
        identicalThroughAtLeastOneBin=sum(a["preBins"] > 0 for a, b in pairs),
        anyAnnouncementInCommonPrefix=preemit,
        differentAnnouncementInCommonPrefix=prefixdiff,
        maxPrefixOutputDifference=earliest,
        isolatedValid=sum(a["valid"] and not b["emit"] for a, b in pairs),
        isolatedHit=sum(a["hit"] and not b["emit"] for a, b in pairs),
        stopFalse=sum(b["emit"] for a, b in pairs),
        bothAbstain=sum(not a["emit"] and not b["emit"] for a, b in pairs),
    )


def audit(rows, out):
    assert (
        len(rows) % 6 == 0
        and out.shape == (len(rows), 12, 38, 9)
        and np.isfinite(out).all()
    )

    def pairs(a, b):
        return list(zip(rows[a::6], rows[b::6]))

    result = dict(
        scenes=len(rows) // 6,
        total=stats(rows),
        byMode={k: stats(rows[i::6]) for i, k in enumerate(GROUPS)},
        light=contrast(pairs(0, 1), 0.0),
        shift=contrast(pairs(0, 2), SHIFT),
        continuation=continuation(pairs(0, 4) + pairs(1, 5), out),
        continuationFixed=continuation(pairs(0, 4), out),
        continuationVariable=continuation(pairs(1, 5), out),
        slow=stats([r for r in rows if (r["T"] or 0) >= 6]),
        byTime={
            str(lo): stats([r for r in rows if r["T"] and lo <= r["T"] < hi])
            for lo, hi in [(0, 3), (3, 4), (4, 6), (6, 8), (8, 10)]
        },
    )
    n = result["scenes"]
    result["upper95IfNoFalseScene"] = (
        1 - 0.05 ** (1 / n) if result["total"]["falseScenes"] == 0 else None
    )
    return result


def main():
    import torch
    from inferir83 import load, predict
    from politica83 import early, policy

    torch.set_num_threads(2)
    for name, digest in json.loads((ROOT / "Huellas.json").read_text()).items():
        if sha(HOME / name) != digest:
            raise ValueError("Cambió el banco independiente")
    with np.load(HOME / "externo.npz", allow_pickle=False) as f:
        x = f["x"]
    assert x.shape == (COUNT * 6, 39, 15, 4)
    meta = json.loads((HOME / "externo.json").read_text())
    for i, r in enumerate(meta[::6]):
        suffix = r["preBins"] + 1
        for a, b in ((0, 4), (1, 5)):
            assert np.array_equal(x[6 * i + a, :suffix], x[6 * i + b, :suffix])
    out = predict(load(), x)
    times, at = early(out, policy())
    rows = records(meta, np.asarray(times), np.asarray(at))
    result = audit(rows, out)
    (ROOT / "Resultados.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )
    with (ROOT / "Lecturas.csv").open("w") as file:
        w = csv.DictWriter(file, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(
        json.dumps(
            {k: result[k] for k in ("total", "light", "shift", "continuation")},
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
