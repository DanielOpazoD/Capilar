"""Evaluation at sensor level; no apparatus for admitting a clinical result."""

import csv
import json
import numpy as np
import torch
from inferir78 import HERE, device, load, predict
from gemelos78 import generate, N, SEED
from rasgos77 import describe
from puerta78 import proposals, design


def metrics(a, t, end):
    # rows grouped by latent hand, four arms, nine summaries
    prob = a[:, :, 0]
    observed = t <= end
    y = np.zeros_like(prob)
    y[:, 0] = observed
    raw = prob >= 0.9
    predicted = a[:, 0, 2]
    err = predicted - t

    def summary(s):
        z = err[s]
        return dict(
            n=len(z),
            mae=float(abs(z).mean()) if len(z) else None,
            hit=int((abs(z) < 0.5).sum()),
            bias=float(z.mean()) if len(z) else None,
        )

    pos = prob[observed, 0]

    def wins(j):
        d = pos - prob[observed, j]
        return float(((d > 1.0e-6) + 0.5 * (abs(d) <= 1.0e-6)).mean())

    return dict(
        brier=float(np.mean((prob - y) ** 2)),
        prior=float(y.mean() * (1 - y.mean())),
        diagnostic90=dict(
            true=int(raw[observed, 0].sum()),
            early=int(raw[~observed, 0].sum()),
            falseByArm=raw[:, 1:].sum(0).tolist(),
            falseHands=int((raw & (y == 0)).any(1).sum()),
        ),
        correctOrder=[wins(j) for j in (1, 2, 3)],
        oracle=summary(observed),
        slow=summary(observed & (t >= 8)),
        at90=summary(observed & raw[:, 0]),
    )


def stopping(x, history, t):
    # Synthetic proxy for a user stopping after an apparent color change.
    horizons = np.array([3.0, 5.0, 7.0, 9.75])
    u = np.median((x[..., 1].astype("f") - x[..., 7].astype("f")), axis=-1)
    threshold = 0.16 * np.maximum(np.median(u[:, :, :4], axis=-1), 1)
    trigger = np.stack(
        [
            np.mean(u[:, :, i - 2 : i + 1], axis=-1) < threshold
            for i in [10, 18, 26, 37]
        ],
        axis=-1,
    )
    trigger[:, :, -1] = True
    selected = trigger.argmax(-1)
    probs = np.stack(history, axis=-1)
    result = {}
    for key, k in [
        ("color", selected),
        (
            "permutado",
            np.random.default_rng(7804)
            .permutation(selected.ravel())
            .reshape(selected.shape),
        ),
    ]:
        pred = np.take_along_axis(probs, k[:, :, None], axis=2)[:, :, 0]
        yes = np.zeros(pred.shape, bool)
        yes[:, 0] = t <= horizons[k[:, 0]]
        result[key] = dict(
            counts=np.bincount(k.ravel()).tolist(),
            brier=float(np.mean((pred - yes) ** 2)),
            nTrue=int(yes.sum()),
            high=int((pred >= 0.9).sum()),
            early=int(((pred[:, 0] >= 0.9) & ~yes[:, 0]).sum()),
            falseByArm=(pred[:, 1:] >= 0.9).sum(0).tolist(),
        )
    return result


def run():
    from examen78 import verify

    verify()
    torch.set_num_threads(2)
    nets = load(device())
    rng = np.random.default_rng(SEED)
    blocks = [generate(rng, 125) for _ in range(N // 125)]
    x, t, limit, amp, shared = [np.concatenate(z) for z in zip(*blocks, strict=True)]
    assert len(x) == N
    del blocks
    assert np.isfinite(x).all()
    observed = x.reshape(N * 4, 38, 13, 24)
    result = {}
    table = []
    history = []
    for end in (3.0, 5.0, 7.0, 9.75):
        p = predict(nets, observed, end)
        groups = {}
        for k, label in enumerate(("completa", "mascara", "luz")):
            a = describe(p[:, k * 9 : k * 9 + 9].mean(1)).reshape(N, 4, 9)
            groups[label] = metrics(a, t, end)
            # When the given prefixes are indistinguishable this includes ties.
            same = shared >= round((end - 0.5) * 4) + 1
            if same.any():
                assert np.max(abs(a[same, 0, 0] - a[same, 1, 0])) < 2.0e-5
        history.append(a[:, :, 0].copy())
        groups["identical"] = int(same.sum())
        result[str(end)] = groups
        if end == 9.75:
            # Evaluate the score alone, without any identity checks or previous reader.
            v = proposals(design(observed, p), p).reshape(N, 4, -1)
            policy = json.loads((HERE / "Politica.json").read_text())
            for key, c in policy.items():
                gate = (
                    (v[:, :, 1] > c["cut"])
                    & (v[:, :, 2] > 0.42)
                    & (v[:, :, 3] > 0.30)
                    & (v[:, :, 4] < 0.9)
                    & (v[:, :, 0] >= 1)
                    & (v[:, :, 0] <= 9.55)
                )
                groups["score" + key] = dict(
                    positives=int(gate[:, 0].sum()),
                    hits=int((gate[:, 0] & (abs(v[:, 0, 0] - t) < 0.5)).sum()),
                    falseByArm=gate[:, 1:].sum(0).tolist(),
                    falseHands=int(gate[:, 1:].any(1).sum()),
                )
            for i in range(N):
                table.append(
                    [
                        i,
                        t[i],
                        limit[i],
                        amp[i],
                        shared[i],
                        *a[i, :, 0],
                        a[i, 0, 2],
                        *v[i, :, 1],
                        v[i, 0, 0],
                    ]
                )
        print(end, groups["identical"], groups["luz"]["brier"], flush=True)
    result["stopping"] = stopping(x, history, t)
    (HERE / "Escalera.json").write_text(json.dumps(result, indent=1, allow_nan=False))
    with (HERE / "Gemelos.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "id T residual amplitude shared pCross pStop pLight pActive median scoreCross scoreStop scoreLight scoreActive proposed".split()
        )
        w.writerows(table)


if __name__ == "__main__":
    run()
