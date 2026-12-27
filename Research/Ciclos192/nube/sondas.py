"""Diagnóstico de distribución y fecha en 143. No cambia combinadores ni umbrales."""

import argparse
import json
from pathlib import Path
import numpy as np
import torch
from comprobar import HERE, network, read, require, sha


def quantiles(p):
    # Misma convención de bordes191.py, con masa uniforme dentro de cada celda.
    w = np.maximum(p[:, :38].astype(float), 1e-10)
    w /= w.sum(1, keepdims=True)
    c = w.cumsum(1)
    i = np.arange(len(p))

    def value(prob):
        j = (c < prob).sum(1)
        return 0.5 + 0.25 * j + 0.25 * (prob - c[i, j]) / w[i, j]

    return value(0.05), value(0.50), value(0.95)


def metrics(p, y, hands, contrast):
    assert np.allclose(p.sum(1), 1) and p.shape == (len(y), 39)
    t = y[:, 1].astype(float)
    pos = y[:, 0] == 1
    risk = 1 - p[:, -1]
    lower, date, upper = quantiles(p)
    pair = np.where(y[:, 2] >= 0)[0]
    control = y[pair, 2].astype(int)
    assert np.array_equal(hands[pair], hands[control])
    assert pos[pair].all() and not pos[control].any()
    edge = np.arange(38) * 0.25 + 0.5
    truth = (t[:, None] <= edge) & pos[:, None]
    cdf = p[:, :38].cumsum(1)

    def measure(ix):
        a, b = t[ix], date[ix]
        err = b - a
        n = len(a)
        if not n:
            return {"n": 0}
        x = a - a.mean()
        return dict(
            n=n,
            hands=len(np.unique(hands[ix])),
            slope=float(x @ (b - b.mean()) / (x @ x)) if x @ x > 1e-9 else None,
            bias=float(err.mean()),
            mae=float(np.abs(err).mean()),
            hits=int((np.abs(err) < 0.5).sum()),
            within90=int(((a >= lower[ix]) & (a <= upper[ix])).sum()),
            span=float((upper[ix] - lower[ix]).mean()),
            meanMass=float(risk[ix].mean()),
        )

    slow = (hands // 10000 == 660) & pos
    assert slow.sum() == 384 and ((t[slow] >= 6) & (t[slow] < 8)).all()
    opt = {}
    for label, ix in [
        ("base", slow & (contrast == 1)),
        ("alto", slow & (contrast > 1)),
    ]:
        assert ix.sum() == 192
        paired = np.where(ix)[0]
        j = y[paired, 2].astype(int)
        assert (j >= 0).all()
        assert (contrast[j] == contrast[paired]).all()
        opt[label] = dict(
            **measure(ix),
            low=measure(ix & (t < 6.25)),
            high=measure(ix & (t >= 7.75)),
            preferred=int((risk[paired] > risk[j]).sum()),
            controlsOver90=int((risk[j] > 0.9).sum()),
        )
    scores = dict(
        contrast=opt,
        rps=float(((cdf - truth) ** 2).mean()),
        brier=float(((risk - pos) ** 2).mean()),
        paired=len(pair),
        preferred=int((risk[pair] > risk[control]).sum()),
        ties=int((risk[pair] == risk[control]).sum()),
        controlsOver90=int(((risk > 0.9) & ~pos).sum()),
        eventsOver90=int(((risk > 0.9) & pos).sum()),
        all=measure(pos),
        slow=measure(slow),
        low=measure(slow & (t < 6.25)),
        high=measure(slow & (t >= 7.75)),
        duration=[
            dict(start=float(a), **measure(slow & (t >= a) & (t < a + 0.25)))
            for a in np.arange(6, 8, 0.25)
        ],
        other=[
            dict(start=float(a), **measure((~slow) & pos & (t >= a) & (t < a + 1)))
            for a in np.arange(0, 10)
        ],
    )
    return scores


def calibration(raw, outcome):
    # Diez intervalos fijos. El valor exacto de uno pertenece al último.
    groups = np.minimum((raw * 10).astype(int), 9)
    bins = []
    for k in range(10):
        mask = groups == k
        n = int(mask.sum())
        if n:
            bins.append(
                dict(
                    k=k,
                    n=n,
                    expected=float(raw[mask].mean()),
                    observed=float(outcome[mask].mean()),
                )
            )
    return dict(
        brier=float(np.mean((raw - outcome) ** 2)),
        ece=sum(abs(r["expected"] - r["observed"]) * r["n"] for r in bins) / len(raw),
        expected=float(raw.mean()),
        observed=float(outcome.mean()),
        bins=bins,
    )


def trust_summary(trust, mean, y, p):
    """La clasificación auxiliar se entrena contra la media, no contra la mediana."""
    compare = y[:, 0] == 1
    error = np.abs(mean - y[:, 1])
    # Masa de la distribución temporal conjunta en una ventana centrada en la media.
    edge = np.arange(38) * 0.25 + 0.5

    def window(radius):
        upper = np.minimum(mean[:, None] + radius, edge)
        lower = np.maximum(mean[:, None] - radius, edge - 0.25)
        return (p[:, :38] * np.clip((upper - lower) / 0.25, 0, 1)).sum(1).clip(0, 1)

    return dict(
        half=calibration(trust[:, 0], compare & (error < 0.5)),
        one=calibration(trust[:, 1], compare & (error < 1)),
        crossingHalf=calibration(1 - p[:, -1], compare & (error < 0.5)),
        crossingOne=calibration(1 - p[:, -1], compare & (error < 1)),
        windowHalf=calibration(window(0.5), compare & (error < 0.5)),
        windowOne=calibration(window(1), compare & (error < 1)),
        nonmonotone=int((trust[:, 0] > trust[:, 1]).sum()),
    )


@torch.inference_mode()
def sensitivity(bank, source, challenge):
    torch.set_num_threads(1)
    require(sha(bank) == read(HERE / "matrices.json")["input"], "Banco distinto")
    with (
        np.load(bank, allow_pickle=False) as f,
        np.load(source, allow_pickle=False) as r,
    ):
        x = f["verifica_x"]
        y = f["verifica_label"]
        hands = r["seed"]
        meta = {row["key"]: row["tissue81"] for row in read(challenge)}
        contrast = np.array([meta.get(k, 0) for k in r["keys"]])
        assert np.array_equal(contrast > 0, hands // 10000 == 660)
        np.testing.assert_array_equal(r["x"], x)
        np.testing.assert_array_equal(r["y"], y[:, :3])
        assert not y[:, 3].any()
    x = torch.from_numpy(x)
    cards = read(HERE / "Entrenamiento.json")
    predictions = []
    trusts = []
    for i in range(8):
        net = network(i, cards[i], HERE / "pesos" / f"{i}.npz")
        outputs = [net(block, aux=True) for block in x.split(160)]
        logits, trust, mean, _ = [torch.cat(batch) for batch in zip(*outputs)]
        predictions.append(logits.softmax(1).double().numpy())
        trusts.append(
            trust_summary(
                trust.sigmoid().double().numpy(), mean.numpy(), y, predictions[-1]
            )
        )
    p = np.asarray(predictions)
    out = dict(n=len(x), hands=len(np.unique(hands)), families=[], individual=[])
    for i, q in enumerate(p):
        out["individual"].append(
            dict(index=i, trust=trusts[i], **metrics(q, y, hands, contrast))
        )
    for i in range(4):
        out["families"].append(
            dict(family=i, **metrics(p[i * 2 : i * 2 + 2].mean(0), y, hands, contrast))
        )
    out["combined"] = metrics(p.mean(0), y, hands, contrast)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bank", type=Path)
    parser.add_argument("verification", type=Path)
    parser.add_argument("challenge", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            sensitivity(args.bank, args.verification, args.challenge),
            indent=2,
            allow_nan=False,
        )
    )
