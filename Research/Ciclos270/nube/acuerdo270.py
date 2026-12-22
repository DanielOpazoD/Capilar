"""Exploración posterior por misma toma y distintas familias. No selecciona una regla de emisión."""

import argparse, json
from pathlib import Path
import numpy as np
import torch
from estres import linear_forecast, area, juntos, HERE, read, sha


def analyze(bank):
    assert sha(bank) == read(HERE / "matrices.json")["input"]
    with np.load(bank, allow_pickle=False) as data:
        x = data["verifica_x"]
        y = data["verifica_label"]
    z, c, r = juntos(x)
    pairs = [linear_forecast(model) for model in z.transpose(1, 0, 2)]
    p, t = (np.stack(values, axis=-1) for values in zip(*pairs))
    event = y[:, 0] > 0
    known = y[:, 5] > 0

    def repeated(values, threshold):
        return (values > threshold).all(1) | (values < -threshold).all(1)

    same_date = repeated(t - y[:, 1:2], 0.5)
    same_decision = ((p > 0.5) != event[:, None]).all(1)
    same_tail = repeated((c[:, :, -5:, 0] - y[:, None, 39:44]).mean(2), 0.02)
    risk = r.mean(1)

    def describe(mask, wrong, col):
        outcome = wrong[mask]
        score = risk[mask, col]
        return dict(
            n=int(mask.sum()),
            shared=int(outcome.sum()),
            rate=float(outcome.mean()),
            auc=area(score, outcome),
            meanScore=float(score.mean()),
        )

    close = np.ptp(t, axis=1) < 0.5
    slow = event & (y[:, 1] >= 6) & (y[:, 1] < 8)
    high = (p > 0.9).all(1)
    return dict(
        source=sha(Path(__file__)),
        scores=sha(HERE / "Estres.json"),
        date=describe(event, same_date, 0),
        dateClose=describe(event & close, same_date, 0),
        dateSlow=describe(slow, same_date, 0),
        dateCloseSlow=describe(slow & close, same_date, 0),
        decision=describe(np.ones_like(event), same_decision, 1),
        tail=describe(known, same_tail, 2),
        strong=dict(
            events=int((high & event).sum()),
            controls=int((high & ~event).sum()),
            sharedDates=int((high & event & same_date).sum()),
        ),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(analyze(ap.parse_args().banco), allow_nan=False, indent=2))
