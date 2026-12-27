"""Pares solo durante el ajuste. Calibración histórica separada, sin examen."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

import alternativa646 as reader
import banco637
import decision636
import decision641
import fusion639

TRAIN = ("e642", "f642")
CALIBRATION = ("g643", "h643")


def observations(bank):
    if bank not in {s + c for s in TRAIN + CALIBRATION for c in banco637.CAMERAS}:
        raise ValueError("Partición excluida del desarrollo")
    a, f, g = banco637.cached(bank)
    with np.load(banco637.WORK / f"{bank}_638.npz", allow_pickle=False) as data:
        h = dict(data)
    valid = a["v"] & f["ok"] & g["ok"] & h["ok"] & np.isfinite(a["clock"])
    a, f, g, h = [{k: v[valid] for k, v in part.items()} for part in (a, f, g, h)]
    previous = decision636.read(a, f, g, "636")
    d = fusion639.fuse(a, f, g, h)
    current = decision641.combine(previous, a["clock"], f, g, h, d)["641S"]
    x = reader.design(a, f, g, h, d)
    if not np.isfinite(x).all() or not d["valid"].all():
        raise ValueError("Se esperaba una matriz válida")
    # La metadata queda separada del vector de características.
    rows = [r for r, ok in zip(banco637.rows(bank), valid, strict=True) if ok]
    meta = dict(
        group=np.array([r["grupo"] for r in rows]),
        bank=np.repeat(bank, len(rows)),
        label=np.array([r["caso"] for r in rows]),
        y=np.array([r["verdad"] or 0.0 for r in rows]),
        source=np.array([r["origen"] for r in rows]),
    )
    return x, (a, f, g, h, d, previous, current), meta


def collect(splits):
    if splits not in (TRAIN, CALIBRATION):
        raise ValueError("Series no autorizadas")
    data = [observations(s + c) for s in splits for c in banco637.CAMERAS]
    x = np.concatenate([z for z, _, _ in data])
    meta = {k: np.concatenate([r[k] for _, _, r in data]) for k in data[0][2]}
    fields = list(zip(*(v for _, v, _ in data), strict=True))
    a, f, g, h, d = [
        {k: np.concatenate([r[k] for r in part]) for k in part[0]}
        for part in fields[:5]
    ]
    previous, current = [np.concatenate(part) for part in fields[5:]]
    return x, (a, f, g, h, d, previous, current), meta


def pairs(meta, mask):
    ids = list(zip(meta["bank"], meta["group"], strict=True))
    yes = meta["label"] == "llega"
    first = {ids[i]: i for i in np.flatnonzero(mask & yes)}
    j = np.array([k for k in np.flatnonzero(mask & ~yes) if ids[k] in first], dtype=int)
    i = np.array([first[ids[k]] for k in j], dtype=int)
    return i, j


def support(values):
    _, _, _, _, d, previous, current = values
    return (
        np.isnan(previous) & np.isnan(current) & d["valid"]
        & (d["t"] > 0) & (d["t"] <= 8)
    )


def train_one(x, y, idx, i, j, k):
    seed = 6460 + k
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mu, scale = x[idx].mean(0), x[idx].std(0).clip(1e-5)
    z = torch.tensor(np.clip((x - mu) / scale, -5, 5), dtype=torch.float)
    target = torch.tensor(y, dtype=torch.float)
    model = nn.Sequential(
        nn.Linear(z.shape[1], 48), nn.SiLU(), nn.Dropout(0.1),
        nn.Linear(48, 20), nn.SiLU(), nn.Linear(20, 1),
    )
    opt = torch.optim.AdamW(model.parameters(), lr=0.004, weight_decay=0.03)
    weight = (0.45, 0.45, 1.5, 1.5, 1.0, 1.0)[k]
    for _ in range(650):
        ix = rng.choice(idx, size=128)
        jk = rng.integers(len(i), size=128)
        batch = np.concatenate([ix, i[jk], j[jk]])
        single, true, negative = model(z[batch]).squeeze(-1).chunk(3)
        loss = nn.functional.binary_cross_entropy_with_logits(single, target[ix])
        loss = loss + weight * nn.functional.softplus(negative - true).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.eval()
    state = [mu, scale, *(t.detach().numpy() for t in model.parameters())]
    with torch.no_grad():
        score = model(z).numpy().ravel()
    np.testing.assert_allclose(reader.forward(x, state), score, atol=1e-5, rtol=1e-5)
    return [t.tolist() for t in state]


def fit(data, destination):
    x, obs, meta = data
    if set(meta["bank"]) != {k + c for k in TRAIN for c in banco637.CAMERAS}:
        raise ValueError("Solo se ajusta con e642 y f642")
    yes = meta["label"] == "llega"
    i, j = pairs(meta, np.ones(len(x), bool))
    mixed = meta["label"][j] == "mixta"
    nets = []
    for k in range(6):
        idx = np.flatnonzero(support(obs)) if k % 2 else np.arange(len(x))
        use = mixed if k < 4 else np.ones(len(j), bool)
        nets.append(train_one(x, yes, idx, i[use], j[use], k))
    doc = dict(
        version=646, campos=reader.FIELDS, series=TRAIN,
        filas=len(x), pares=len(i), mixtas=int(mixed.sum()), redes=nets,
    )
    with destination.open("x") as out:
        json.dump(doc, out, separators=(",", ":"), allow_nan=False)
    return [[np.asarray(a) for a in net] for net in nets]


def report(data, nets):
    x, obs, meta = data
    _, f, g, h, d, prior, base = obs
    y = meta["y"]
    mask = support(obs)
    t = d["t"]
    learned, confidence = reader.margins(x, t, d["mixed"], nets)
    eligible, broad, strict = reader.select(f, g, h, d, prior, base, d["valid"], confidence)
    i, j = pairs(meta, mask)
    mix = meta["label"][j] == "mixta"
    copies = meta["label"][j] == "copia"
    print("Filas y abstenciones en ventana", len(y), mask.sum())
    print("Parejas mixtas y copias", mix.sum(), copies.sum())
    for name, score in [
        ("639", -d["mixed"]), ("MLP", learned),
        ("mitades", 0.5 * (learned - d["mixed"])), ("646", confidence),
    ]:
        difference = score[i] - score[j]
        np.testing.assert_allclose(difference[copies], 0, atol=1e-5)
        pair = (difference > 0) + 0.5 * (difference == 0)
        gen = meta["source"][i] == "general"
        maximum = score[eligible & (y == 0)].max()
        top = eligible & (score > maximum)
        print(name, "orden mixtas total y general", pair[mix].mean(), pair[mix & gen].mean(),
              "máximo negativo, cifras superiores y generales", maximum,
              top.sum(), (top & (meta["source"] == "general")).sum())
    for name, selected in [("elegibles", eligible), ("estricta", strict), ("amplia", broad)]:
        yes = selected & (y > 0)
        general = yes & (meta["source"] == "general")
        error = abs(t[yes] - y[yes])
        print(name, "cifras, familias, aciertos, MAE, ≥6 s", yes.sum(),
              len(set(meta["group"][yes])), (error < 0.5).sum(), error.mean(),
              (yes & (y >= 6)).sum())
        print("General, familias, aciertos", general.sum(), len(set(meta["group"][general])),
              (general & (abs(t - y) < 0.5)).sum())
        print("Alarmas", np.unique(meta["label"][selected & (y == 0)], return_counts=True))
        print("Por banco", np.unique(meta["bank"][yes], return_counts=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ajustar", type=Path, help="Destino nuevo de los pesos")
    args = parser.parse_args()
    torch.set_num_threads(1)
    training = collect(TRAIN)
    nets = fit(training, args.ajustar) if args.ajustar else reader.parameters()
    report(training, nets)
    calibration = collect(CALIBRATION)
    if set(training[2]["group"]) & set(calibration[2]["group"]):
        raise ValueError("Familias compartidas entre entrenamiento y calibración")
    report(calibration, nets)
