"""Trazabilidad de pares de prefijo idéntico en cuatro cohortes sintéticas."""

import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train265 import common_prefix
from comprobar import HERE, read, sha


def cohorts(bank, fields):
    manifest = read(HERE / "matrices.json")
    assert sha(bank) == manifest["input"]
    report = dict(bank=sha(bank), script=sha(Path(__file__)), rows={})
    seeds_seen = set()
    with np.load(bank, allow_pickle=False) as z:
        assert set(z.files) == set(manifest["hashes"])
        for group, parts in (("entrena", (125, 131, 137)), ("verifica", (143,))):
            x = z[group + "_x"]
            y = z[group + "_label"]
            for kind, raw in [("_x", x), ("_label", y)]:
                assert (
                    hashlib.sha256(raw.tobytes()).hexdigest()
                    == manifest["hashes"][group + kind]
                )
            identities = []
            offset = 0
            for k in parts:
                with np.load(fields / f"z{k}.npz", allow_pickle=False) as fields_k:
                    n = len(fields_k["x"])
                    assert n == manifest["cohorts"][str(k)]
                    np.testing.assert_array_equal(x[offset : offset + n], fields_k["x"])
                    labels = fields_k["y"]
                    np.testing.assert_array_equal(
                        y[offset : offset + n, :2], labels[:, :2]
                    )
                    np.testing.assert_array_equal(
                        y[offset : offset + n, 2],
                        np.where(labels[:, 2] < 0, -1, labels[:, 2] + offset),
                    )
                    seeds = fields_k["seed"]
                    assert not (set(seeds) & seeds_seen)
                    seeds_seen.update(seeds)
                    identities.extend(seeds)
                    offset += n
            assert offset == len(y) == len(x) and not y[:, 3].any()
            hand = np.unique(identities, return_inverse=True)[1]
            positive = np.flatnonzero(y[:, 2] >= 0)
            negative = y[positive, 2].astype(int)
            assert (hand[positive] == hand[negative]).all()
            deficit = y[negative, -1]
            prior = (
                (y[negative, 4] == 1)
                & (y[positive, 5] == 1)
                & (y[negative, 5] == 1)
                & (deficit >= 0.1001)
                & (deficit <= 0.12)
            )
            within = positive[prior]
            matched = np.all(x[positive, :20] == x[negative, :20], axis=(1, 2))
            latent = np.all(abs(y[positive, 6:26] - y[negative, 6:26]) < 1e-5, axis=1)
            separates = np.any(x[positive, 20:] != x[negative, 20:], axis=(1, 2))
            hard = positive[prior & matched & latent & separates]
            selected = common_prefix(
                torch.from_numpy(x), torch.from_numpy(y), torch.from_numpy(positive)
            )
            np.testing.assert_array_equal(hard, selected.numpy())
            row = dict(
                total=len(x),
                hands=len(np.unique(hand)),
                paired=len(positive),
                range=len(within),
                prefix=int((prior & matched & latent).sum()),
                distinct=len(hard),
                indistinguishable=int((prior & matched & latent & ~separates).sum()),
                hardHands=len(np.unique(hand[hard])),
            )
            if group == "verifica":
                row.update(hand=hand.tolist(), positive=hard.tolist())
            report["rows"][group] = row
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    ap.add_argument("--celdas", type=Path, required=True)
    args = ap.parse_args()
    torch.set_num_threads(1)
    print(
        json.dumps(
            cohorts(args.banco, args.celdas), separators=(",", ":"), allow_nan=False
        )
    )
