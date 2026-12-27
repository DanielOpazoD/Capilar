"""411. Evidencia de recuperación frente a una detención de la misma escena."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("Pesos411.npz")


def _features(x):
    """Observaciones ópticas exclusivamente, sin tiempos estimados ni identificadores."""
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Se esperan perfiles finitos de 38 ventanas y 124 canales")
    # Ocho bloques de 1 a 1,5 s desde la primera observación hasta la cola.
    starts = [0, 4, 10, 16, 21, 25, 29, 33]
    ends = [*starts[1:], 38]

    def windows(series):
        return np.stack(
            [series[:, a:b].mean(1) for a, b in zip(starts, ends, strict=True)], 1
        )

    terms = []
    # Tres estimaciones ópticas de la misma región. La primera ya está normalizada.
    for start in (36, 56, 80):
        s = x[:, :, start : start + 13].astype(float)
        if start == 56:
            # Si no hay testigo exterior, no equiparar su ausencia a color normal.
            trust = x[:, :, 69:70]
            w = windows(trust)
            blocks = windows(s * trust) / np.maximum(w, 0.05)
            terms.append(w[..., 0])
        else:
            blocks = windows(s)
        base = blocks[:, :1]
        if start != 36:
            floor = np.maximum(0.06, x[:, :1, 31:32] * 0.1)
            scale = np.maximum(0.2 * np.median(base, axis=2, keepdims=True), floor)
            blocks = blocks / np.hypot(base, scale)
        med = np.median(blocks, 2)
        terms.extend((med, np.median(abs(blocks - med[..., None]), 2)))
        # Cuánto progreso queda en el mismo tejido a 1, 2 y 3 s del final.
        delta = blocks[:, -4:-1] - blocks[:, -1:]
        terms.extend([np.median(delta, 2), np.tanh(delta * 15).mean(2)])
        # Un final aparente por traslación común puede dejar una huella central.
        inner = blocks[:, :, :5].mean(2)
        edge = blocks[:, :, 5:].mean(2)
        terms.append((inner - edge)[:, -4:])
        # Una meseta estable debe mostrar cambios comparables al ruido intrabloque.
        jitter = np.median(abs(np.diff(s[:, -14:], axis=1)), 2)
        terms.append(np.stack([jitter[:, :6].mean(1), jitter[:, 6:].mean(1)], 1))
    # Concordancia, diferencia transversal y discrepancia entre los testigos.
    context = windows(
        x[
            :,
            :,
            [
                6,
                10,
                13,
                14,
                18,
                19,
                52,
                54,
                55,
                74,
                76,
                77,
                78,
                79,
                95,
                96,
                98,
                100,
                101,
                107,
            ],
        ]
    )
    terms.extend((context[:, 0], context[:, -1], context[:, -3:-1].mean(1)))
    terms.append(context[:, -2] - context[:, -1])
    return np.concatenate(terms, axis=1).astype("f")


@lru_cache(maxsize=1)
def _params():
    with np.load(FILE, allow_pickle=False) as archive:
        return dict(archive)


def _logits(z, params):
    z = ((z.astype(float) - params["mean"]) / params["std"]).clip(-5, 5)
    outputs = []
    for i in range(len(params["weights"])):
        h = np.tanh(z @ params[f"a{i}"] + params[f"b{i}"])
        outputs.append(h @ params[f"c{i}"] + params[f"d{i}"])
    return np.stack(outputs, 1) @ params["weights"]


def score(x):
    """Probabilidad en una población equilibrada de llegadas y controles simulados."""
    x = np.asarray(x)
    f = _features(x)
    p = _params()
    prob = 1 / (1 + np.exp(-(_logits(f, p) * p["slope"] + p["bias"]).clip(-25, 25)))
    # Convención para perfiles sin observaciones. La validez óptica se exige aparte.
    return np.where((x[:, :, 36:49] != 0).any((1, 2)), prob, 0.0)


def _fit(features, labels, verify, verify_label):
    import torch
    from torch import nn
    from torch.nn import functional as F

    torch.set_num_threads(1)
    params = {"mean": features.mean(0), "std": np.maximum(features.std(0), 1e-4)}

    def normalize(z):
        return torch.tensor(((z - params["mean"]) / params["std"]).clip(-5, 5))

    x = normalize(features)
    v = normalize(verify)
    y = torch.tensor((labels[:, 0] > 0).astype("f"))
    target = torch.tensor((verify_label[:, 0] > 0).astype("f"))
    positives = np.flatnonzero((labels[:, 0] > 0) & (labels[:, -1] >= 0))
    negatives = labels[positives, -1].astype(int)
    assert np.all(labels[negatives, 1] == 1) and np.array_equal(
        labels[negatives, -1], positives
    )
    versions = [0.0, 0.0, 1.0, 1.0, 1.0, 1.0]
    params["weights"] = np.full(len(versions), 1 / len(versions))
    for i, k in enumerate(versions):
        torch.manual_seed(41101 + i)
        net = nn.Sequential(
            nn.Linear(features.shape[1], 48), nn.Tanh(), nn.Linear(48, 1)
        )
        opt = torch.optim.AdamW(net.parameters(), lr=0.004, weight_decay=0.02)
        best = 1e6
        for epoch in range(45):
            net.train()
            for j in torch.randperm(len(y)).split(256):
                ids = torch.randint(0, len(positives), (96,)).numpy()
                idx = torch.cat(
                    [
                        j,
                        torch.from_numpy(positives[ids]),
                        torch.from_numpy(negatives[ids]),
                    ]
                )
                logits = net(F.dropout(x[idx], p=0.08, training=True)).flatten()
                ce = F.binary_cross_entropy_with_logits(logits[: len(j)], y[j])
                # Comparar con exactamente la misma mano, cinética y cámara.
                # Evitar que el ruido aleatorio del dropout cambie una pareja idéntica.
                contrast = net(x[idx[len(j) :]]).reshape(2, -1)
                pair = F.softplus(contrast[1] - contrast[0]).mean()
                loss = ce + k * pair
                opt.zero_grad()
                loss.backward()
                opt.step()
            net.eval()
            with torch.no_grad():
                err = float(
                    F.binary_cross_entropy_with_logits(net(v).flatten(), target)
                )
                if err < best:
                    best = err
                    params[f"a{i}"] = net[0].weight.numpy().T.copy()
                    params[f"b{i}"] = net[0].bias.numpy().copy()
                    params[f"c{i}"] = net[2].weight.numpy()[0].copy()
                    params[f"d{i}"] = net[2].bias.numpy().copy()
                    params[f"epochs{i}"] = epoch + 1
        print(i, round(best, 4), params[f"epochs{i}"])
    return params


def train():
    from datos402 import V
    from scipy.optimize import minimize

    with np.load(V / "nube/banco402.npz", allow_pickle=False) as arch:
        train_data = _features(arch["entrena_x"])
        labels = arch["entrena_label"]
        check = _features(arch["verifica_x"])
        test = arch["verifica_label"]
    params = _fit(train_data, labels, check, test)
    idx = np.load(V / "calibra.npy")
    table = json.loads((V / "previos.json").read_text())
    assert max(idx) < 8744
    t = np.asarray([bool(table[i]["T"]) for i in idx], float)
    z = _features(np.load(V / "features.npy", mmap_mode="r")[idx])
    o = _logits(z, params)

    def risk(b):
        a = o * b[0] + b[1]
        return np.mean(np.logaddexp(0, a) - t * a)

    optimum = minimize(risk, [1.0, 0.0], bounds=((0.0, 10.0), (-10.0, 10.0)))
    assert optimum.success
    assert t.mean() == 0.5
    params["slope"], params["bias"] = optimum.x
    print("calibra", optimum.x, optimum.fun)
    np.savez_compressed(FILE, **params)
    _params.cache_clear()


def diagnostics():
    """Revisión abierta en los dos bancos anteriores con los pesos ya fijados."""
    import csv

    import banco406
    from datos402 import V, expand, observations

    result = {}
    for number, data, folder in [
        (400, np.load(V / "features.npy", mmap_mode="r")[8744:], "Ciclos396"),
        (
            406,
            np.concatenate(
                [
                    expand(
                        observations(banco406.profiles(tag), banco406.inputs(tag)),
                        banco406.profiles(tag),
                    )
                    for tag in banco406.GROUPS
                ]
            ),
            "Ciclos402",
        ),
    ]:
        with (FILE.parent.parent / folder / f"Evaluacion{number}.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        if number == 406:
            original = banco406.read()
        else:
            original = json.loads((V / "previos.json").read_text())[8744:]
        assert all(
            a["key"] == b["key"] and a["sha"] == b["sha"]
            for a, b in zip(rows, original, strict=True)
        )
        p = score(data)
        masks = [
            np.array([r["case"] == case for r in rows])
            for case in ["llega", "detenida", "nula"]
        ]
        ok = np.array([bool(r["final_side"]) for r in rows])
        actual = np.array([float(r["T"] or 0) for r in rows])
        flags = np.array(
            [
                float(r["final_at"] or 0)
                < float(r["start"]) + float(r["T"] or 0) - 1e-7
                for r in rows
            ]
        )
        useful = (
            np.array(
                [
                    r["final_side"] == "1"
                    if t >= 8
                    else r["final_side"] == "-1"
                    and abs(float(r["final_t"] or 0) - t) < 0.5
                    for r, t in zip(rows, actual, strict=True)
                ]
            )
            & masks[0]
            & ~flags
        )

        def counts(mask, indicators=(*masks, useful)):
            return [int((mask & y).sum()) for y in indicators]

        # Una pareja por combinación de condiciones de laboratorio.
        def key(r):
            return tuple(r[k] for k in ["seed", "family", "crf", "motion", "light"])

        controls = {key(r): i for i, r in enumerate(rows) if r["case"] == "detenida"}
        paired = np.array([controls[key(r)] for r in rows if r["case"] == "llega"])
        assert len(set(paired)) == len(paired) == 384
        diff = p[masks[0]] - p[paired]
        # El orden no depende de la calibración monótona.
        # Cada brazo usa semillas diferentes, no es un ensayo causal del término.
        arms = {}
        z = _features(data)
        for name, weights in [
            ("clasificacion", [0.5, 0.5, 0, 0, 0, 0]),
            ("contraste", [0, 0, 0.25, 0.25, 0.25, 0.25]),
        ]:
            logits = _logits(z, {**_params(), "weights": np.asarray(weights)})
            cmp = logits[masks[0]] - logits[paired]
            arms[name] = float(np.mean((cmp > 0) + 0.5 * (cmp == 0)))
        trial = {
            "orderingByArm": arms,
            "equal": int(sum(diff == 0)),
            "equalFiles": int(
                sum(
                    rows[i]["sha"] == rows[j]["sha"]
                    for i, j in zip(np.flatnonzero(masks[0]), paired, strict=True)
                )
            ),
            "brier": float(np.mean((p - masks[0]) ** 2)),
            "pairs": float(np.mean((diff > 0) + 0.5 * (diff == 0))),
            "pairs05": int(sum(diff > 0.05)),
            "fp": [float(v) for v in p[ok & (~masks[0] | flags)]],
            "thresholds": {
                str(k): [counts(p >= k), counts(ok & (p >= k))]
                for k in [0, 0.35, 0.45, 0.50, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]
            },
        }
        result[number] = trial
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--diagnostico", action="store_true")
    if parser.parse_args().diagnostico:
        print(json.dumps(diagnostics(), allow_nan=False, indent=2))
    else:
        train()
