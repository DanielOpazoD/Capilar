import numpy as np
import json
from rasgos77 import HOME, HERE, records, aligned
from modelo77 import TRAIN, CAL


def candidate(r, c, g):
    """All times are relative to q.start until emission."""
    old = r["new"]
    q = r["q"]
    z = r["z"]
    j = r["judge"]
    prior = r["route"]["t"]
    logit, delta, direct, _, prob, mean, median, mode, peak, width = g
    # Prefer a concentrated mode if it disagrees with the mean.
    near = abs(mode - mean) < 0.5
    estimate = median if near else mode
    values = [prior, c[1], c[2], delta, direct, mean, median, estimate, mode]
    # Reconstruct the same clock origin for existing events.
    if old:
        off = q["start"] - old["onset"]
        v = old["t90"]
        values = [
            x + off if 0.5 <= x + off <= 9.90 and abs(x + off - v) <= 1.5 else v
            for x in values
        ]
    stable = (
        not q["interrupted"]
        and q["regions"] >= 9
        and q["quality"] >= 0.75
        and q["clip"] <= 0.18
        and q["support"] >= 12
        and q["delta"] <= 0.30
    )
    support = (
        stable
        and len(z["tests"]) == 6
        and z["gradient"] >= 1
        and z["minVote"] >= 1
        and z["shape"] >= 1
        and z["upper"] < 0.09
        and j["z"] > 1.5
        and z["probability"] > 0.80
        and abs(estimate - delta) < 0.65
        and peak > 0.35
        and 1 <= estimate <= 9.5
    )
    # Require joint evidence across the old measurements and the new representation.
    confidence = min(logit, c[0]) + 0.50 * np.log(max(prob, 1e-6) / max(1 - prob, 1e-6))
    return np.array(values), bool(support), float(confidence)


def read(g):
    rows = records(g)
    a, b = [np.load(HOME / "datos" / f"{g}.{i}.npy") for i in range(2)]
    for r, c, p in zip(aligned(rows), a, b, strict=True):
        r["proposal"] = candidate(r, c, p)
    return rows


def revise(old, q, proposal, policy, method=None):
    if proposal is None:
        return old
    v, good, conf = proposal
    if old:
        k, w = policy["time"] if method is None else method
        return dict(
            t90=float(old["t90"] * (1 - w) + w * v[k]),
            at=old["at"],
            onset=old["onset"],
            reviewAt=max(old.get("reviewAt", old["at"]), q["start"] + 9.9),
        )
    if not good or conf <= policy["cut"] or method is not None:
        return None
    return dict(
        t90=float(v[7]),
        onset=q["start"],
        at=q["start"] + 9.9,
        reviewAt=q["start"] + 9.9,
    )


def fit():
    # Ranking by validation hands only. All historical controls may veto an extension.
    stats = []
    high = []
    check = []
    for group in CAL + TRAIN:
        for r in read(group):
            if "proposal" not in r:
                continue
            v, s, c = r["proposal"]
            if r["new"]:
                if group in CAL and r["76"]["valid"]:
                    stats.append([r["T"], r["new"]["t90"], *v])
            elif s:
                if not r["T"] or r["q"]["start"] + 9.9 < r["start"] + r["T"]:
                    high.append(c)
                elif group in CAL:
                    check.append((c, abs(v[7] - r["T"])))
    y, t, *vals = np.array(stats).T
    trials = []
    for k, a in enumerate(vals):
        for w in (0.0, 0.25, 0.50, 0.75, 1.0):
            error = abs((1 - w) * t + w * a - y)
            trials.append(
                dict(
                    time=[k, w],
                    mae=error.mean(),
                    hits=int(sum(error < 0.5)),
                    cost=error.mean() + 0.35 * (error >= 0.5).mean(),
                )
            )
    eligible = [
        a
        for a in trials
        if a["mae"] <= trials[0]["mae"] and a["hits"] >= trials[0]["hits"]
    ]
    pick = min(eligible, key=lambda a: a["cost"])
    cut = max(high, default=1.e6) + 0.10
    rescued = [e for c, e in check if c > cut]
    policy = dict(
        time=pick["time"],
        cut=cut,
        calibration=len(y),
        trials=trials,
        negativeCandidates=len(high),
        rescued=rescued,
    )
    (HERE / "Politica.json").write_text(json.dumps(policy, indent=1))
    print(pick, cut, len(high), rescued)


if __name__ == "__main__":
    fit()
