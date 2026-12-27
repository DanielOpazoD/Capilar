"""Geometría sobre píxeles conservados, sin desenlaces de lectores de tiempo."""

from pathlib import Path
from hashlib import sha256
import json
import numpy as np
import cv2 as cv
from centro462 import registration
from rastreo459 import SLOTS, TIMES, K, norm
from mapas462 import WORK, LOCAL
import banco466


def measure(d, check):
    if "reject" in d:
        return dict(support=0, reject=d["reject"].item(), inverse=0.0)
    xy = np.zeros((39, 2), dtype="f")
    xy[0] = d["center"]
    xy[SLOTS] = d["centers"]
    s, samples = registration(d["rest"], d["frames"], xy)
    target = d["trajectory"][:, K]
    prior = xy[SLOTS]
    result = dict(
        previous=norm(prior - target),
        initial=float(norm(xy[0] - d["atlas"][0])),
        support=0,
        score=s["score"],
        inverse=float(d["maxerr"]),
    )
    if check:
        key = next(
            r["key"]
            for r in json.loads((banco466.ROOT / "meta" / f"{check}.json").read_text())
            if r["sha"] == d["sha"].item()
        )
        with np.load(LOCAL / (key + ".npz"), allow_pickle=False) as z:
            assert z["sha"].item() == d["sha"].item()
            if samples is not None:
                assert np.array_equal(z["frames"][..., 2], d["frames"])
                assert np.array_equal(z["rest"][..., 2], d["rest"])
                assert np.allclose(z["centers"], samples["centers"], atol=1e-5, rtol=0)
    if samples is None:
        return result
    new = samples["centers"]
    correction = samples["anchor"] - xy[0]
    raw = new - correction @ samples["affine"]
    valid = samples["valid"]
    return dict(
        result,
        support=int(valid.sum()),
        use=valid,
        corrected=float(norm(samples["anchor"] - d["atlas"][0])),
        registration=norm(raw - target),
        center=norm(new - target),
    )


def stats(errors):
    e = np.asarray(errors)
    return dict(
        n=len(e),
        mean=float(e.mean()),
        median=float(np.median(e)),
        p90=float(np.quantile(e, 0.9)),
        above2=int(np.sum(e > 2)),
    )


def summary(rows):
    usable = [r for r in rows if r["support"]]

    def valid(r, k):
        return r[k][r["use"]]

    all_elements = {
        k: stats(np.concatenate([valid(r, k) for r in usable]))
        for k in ("previous", "registration", "center")
    }
    means = np.array(
        [
            [valid(r, k).mean() for k in ("previous", "registration", "center")]
            for r in usable
        ]
    )
    rng = np.random.default_rng(462)
    diff = means[:, 2] - means[:, 0]
    boot = diff[rng.integers(len(diff), size=(10000, len(diff)))].mean(1)
    ci = np.quantile(boot, [0.025, 0.975])
    # El límite 0,45 procede del veto de registro 460. No se usa para ajustar el centro.
    score = np.array([r["score"] for r in usable])
    quality = {}
    for key, mask in [("alta", score >= 0.45), ("baja", score < 0.45)]:
        errs = means[mask, 2]
        quality[key] = stats(errs) if len(errs) else None
    return dict(
        quality=quality,
        hands=len(rows),
        identified=len(usable),
        frames=len(rows) * len(TIMES),
        accepted=sum(r["support"] for r in usable),
        maxInverse=float(max(r["inverse"] for r in rows)),
        rejectedBeforeRegistration=sum("reject" in r for r in rows),
        baselineAll=stats(
            np.concatenate([r["previous"] for r in rows if "previous" in r])
        ),
        resting={k: stats([r[k] for r in usable]) for k in ("initial", "corrected")},
        common=all_elements,
        handsBetter=int((diff < 0).sum()),
        handsWorse=int((diff > 0).sum()),
        changeMeanPerHand=float(diff.mean()),
        bootstrap95=ci.tolist(),
        handsMeanAbove4=[int((v > 4).sum()) for v in means.T],
    )


def run():
    cv.setNumThreads(1)
    data = {}
    groups = {
        "454": list(range(31016001, 31016017)),
        **{k: list(v) for k, v in banco466.GROUPS.items()},
    }
    for name, seeds in groups.items():
        rows = []
        for seed in seeds:
            file = (
                WORK.parent / "ciclos456/track" if name == "454" else WORK / "verdad"
            ) / f"{seed}.npz"
            with np.load(file, allow_pickle=False) as d:
                rows.append(measure(d, seed if name != "454" else None))
        data[name] = rows
    data["reserved"] = data["examen"] + data["replica"]
    metrics = {k: summary(v) for k, v in data.items()}
    result = dict(
        source=sha256(
            Path(__file__).with_name("centro462.py").read_bytes()
        ).hexdigest(),
        times=TIMES.tolist(),
        metrics=metrics,
    )
    dest = Path(__file__).with_name("Geometria462.json")
    dest.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    print(metrics["reserved"])


if __name__ == "__main__":
    run()
