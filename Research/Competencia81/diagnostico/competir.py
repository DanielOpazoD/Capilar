"""Evaluación auxiliar. Sin acceso a la regla de admisión ni ajuste de pesos."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import torch

from banco81 import HOME, compact
from red81 import HORIZONS, Net, compare, optical

ROOT = Path(__file__).resolve().parent
GRID = 0.50 + 0.25 * np.arange(38)
AVAILABLE = np.arange(38)[:, None] >= np.array(HORIZONS)[None]
FAMILIES = {
    "base": slice(0, 3),
    "auxiliar": slice(3, 6),
    "competencia": slice(6, 9),
    "amplitud": slice(9, 12),
    "ambas": slice(6, 12),
}


def profiles(records):
    inputs = []
    start = []
    ids = {}
    for r in records:
        with np.load(HOME / "raw" / f"{r['key']}.npz") as d:
            assert d["digest"].item() == r["sha"]
            if not d["x"].size:
                continue
            ids[r["key"]] = len(inputs)
            inputs.append(compact(d["x"]))
            start.append(float(d["start"]))
    assert len(inputs) == len(ids)
    return np.stack(inputs).astype("f"), np.array(start), ids


def pairs(records, x, starts, ids):
    # Only fully pre- or post-divergence target bins. Exclude the straddling bin.
    for i in range(0, len(records), 6):
        for k in (i, i + 2):
            a, b = records[k : k + 2]
            assert (
                a["seed"] == b["seed"]
                and a["T"]
                and b["case"] == "parada"
                and b["T"] is None
            )
            assert a["fps"] == b["fps"] == 30 and a["start"] == b["start"]
            if a["key"] not in ids or b["key"] not in ids:
                continue
            j, l = ids[a["key"]], ids[b["key"]]
            fork = b["fork"] / b["fps"]
            bins = GRID[None, :] + starts[[j, l], None]
            pre = bins.max(0) + 0.125 <= fork + 1e-7
            post = bins.min(0) - 0.125 >= fork - 1e-7
            n = int(pre.sum())
            same = bool(abs(starts[j] - starts[l]) < 1e-7)
            prefix = x[j, : n + 1] - x[l, : n + 1]
            meta = dict(
                seed=a["seed"],
                positive=a["key"],
                stop=b["key"],
                mode=b["mode"],
                t90=a["T"],
                fork=fork,
                sameStart=same,
                preBins=n,
                postBins=int(post.sum()),
                identical=same and not np.any(prefix),
                maxRGB=float(abs(prefix[..., :3]).max()),
                maxQuality=float(abs(prefix[..., 3]).max()),
            )
            yield j, l, pre, post, meta


@torch.inference_mode()
def infer(nets, x, end):
    device = next(nets[0].parameters()).device
    chunks = []
    for a, b in zip(range(0, len(x), 48), range(48, len(x) + 48, 48), strict=True):
        batch = torch.as_tensor(x[a:b], device=device)
        cutoff = torch.as_tensor(end[a:b], dtype=torch.float32, device=device)
        u = optical(batch)[0]
        persist = compare(u, u[..., None, None].expand(-1, -1, -1, -1, 3, 2))[..., 0]
        pred = [net(batch, cutoff) for net in nets]
        prob = torch.stack([z[1].sigmoid() for z in pred], 1)
        errs = torch.stack([z[3] for z in pred], 1)
        neutral = torch.stack(
            [compare(u, z[4].mean(-1, keepdim=True))[..., 0] for z in pred], 1
        )
        chunks.append(
            tuple(t.cpu().numpy().astype(float) for t in (prob, errs, persist, neutral))
        )
    return tuple(np.concatenate(col) for col in zip(*chunks, strict=True))


@torch.inference_mode()
def suffix_test(nets, x):
    # Prefixes of extracted tensors, not of the camera/tracker.
    batch = torch.as_tensor(x[:6], device=next(nets[0].parameters()).device)
    peak = 0.0
    for n in (4, 12, 21, 32):
        cutoff = batch.new_full((len(batch),), float(GRID[n - 1]))
        alt = batch.clone()
        alt[:, n + 1 :] = 255 - alt[:, n + 1 :]
        for net in nets:
            a = net(batch, cutoff)
            b = net(alt, cutoff)
            for k, (u, v) in enumerate(zip(a, b, strict=True)):
                if k > 1:
                    u, v = u[:, :n], v[:, :n]
                peak = max(peak, float((u - v).abs().max().item()))
    assert peak <= 1e-5
    return peak


def average(x):
    return float(np.mean(x)) if len(x) else None


def statistic(d):
    d = np.array([v for v in d if v is not None])
    return dict(
        n=len(d),
        mean=average(d),
        meanAbsolute=average(abs(d)),
        concordance=average((d > 1.0e-6) + 0.5 * (abs(d) <= 1.0e-6)),
        ties=int((abs(d) <= 1.0e-6).sum()),
    )


def bootstrap(cases):
    counts = {}
    for row in cases:
        value = row["after"]
        if value is None:
            continue
        v = counts.setdefault(row["seed"], [0, 0])
        v[0] += 1 if value > 1e-6 else 0.5 if abs(value) <= 1e-6 else 0
        v[1] += 1
    if len(counts) < 2:
        return None
    x = np.asarray(list(counts.values()))
    y = x[np.random.default_rng(81546).integers(len(x), size=(10000, len(x)))].sum(1)
    return np.quantile(y[:, 0] / y[:, 1], [0.025, 0.975]).tolist()


def summarize(group, records, nets):
    x, starts, ids = profiles(records)
    pairs_list = list(pairs(records, x, starts, ids))
    stop = np.full(len(x), GRID[-1])
    for j, l, pre, post, meta in pairs_list:
        if pre.any():
            stop[[j, l]] = GRID[pre][-1]
    before = infer(nets, x, stop)[0]
    prob, errors, persist, neutral = infer(nets, x, np.full(len(x), GRID[-1]))
    assert all(np.isfinite(t).all() for t in (prob, errors, persist, before, neutral))
    truth = np.array([r["T"] is not None for r in records if r["key"] in ids])
    report = dict(
        profiles=len(x),
        total=len(records),
        possiblePairs=len(records) // 3,
        paired=len(pairs_list),
        sameStart=sum(m["sameStart"] for *_, m in pairs_list),
        identicalPrefix=sum(bool(m["identical"]) for *_, m in pairs_list),
        maxSuffixDifference=suffix_test(nets, x),
        families={},
    )
    detail = []
    for name, sl in FAMILIES.items():
        p = prob[:, sl].mean(1)
        p0 = before[:, sl].mean(1)
        err = errors[:, sl].mean(1)
        delta = err[..., 1] - err[..., 0]
        balanced = neutral[:, sl].mean(1)
        stats = dict(
            brier=float(np.mean((p - truth) ** 2)),
            meanAbsoluteGateChangeVsAux=average(abs(p - prob[:, 3:6].mean(1))),
        )
        # Evaluate both sides at equal weight. Never substitute a missing partner.
        cases = []
        for j, l, pre, post, meta in pairs_list:
            entry = dict(
                group=group,
                family=name,
                **meta,
                gateFinal=float(p[j] - p[l]),
                gatePrefix=float(p0[j] - p0[l]) if pre.any() else None,
            )
            if name != "base":
                for phase, mask in [("before", pre), ("after", post)]:
                    use = mask[:, None] & AVAILABLE
                    entry[phase] = average((delta[j] - delta[l])[use])
                    entry[phase + "Positive"] = average(delta[j][use])
                    entry[phase + "Stop"] = average(delta[l][use])
                entry["positiveLoss"] = average(err[j, ..., 0][AVAILABLE])
                entry["stopLoss"] = average(err[l, ..., 1][AVAILABLE])
                entry["neutralLoss"] = average(
                    ((balanced[j] + balanced[l]) / 2)[AVAILABLE]
                )
                entry["persistencePositive"] = average(persist[j][AVAILABLE])
                entry["persistenceStop"] = average(persist[l][AVAILABLE])
            cases.append(entry)
        for metric in ("gatePrefix", "gateFinal"):
            stats[metric] = statistic([c[metric] for c in cases])
        if name != "base":
            for metric in ("before", "after", "afterPositive", "afterStop"):
                stats[metric] = statistic([c[metric] for c in cases])
            stats["postCI"] = bootstrap(cases)
            stats["byHorizon"] = {}
            for k, h in enumerate(HORIZONS):
                idx = np.array([[j, l] for j, l, *_ in pairs_list], dtype=int).reshape(
                    -1, 2
                )
                match = err[idx[:, 0], h:, k, 0] + err[idx[:, 1], h:, k, 1]
                fixed = persist[idx[:, 0], h:, k] + persist[idx[:, 1], h:, k]
                stats["byHorizon"][str(h / 4)] = dict(
                    matched=average(match / 2),
                    persistence=average(fixed / 2),
                    neutral=average(balanced[idx, h:, k]),
                )
            stats["neutral"] = average([c["neutralLoss"] for c in cases])
            stats["matched"] = average(
                [(c["positiveLoss"] + c["stopLoss"]) / 2 for c in cases]
            )
            stats["persistence"] = average(
                [(c["persistencePositive"] + c["persistenceStop"]) / 2 for c in cases]
            )
        report["families"][name] = stats
        detail.extend(cases)
    return report, detail


def test():
    rows = json.loads((HOME / "ajuste/3650001.json").read_text())
    assert all(r["seed"] == 3650001 for r in rows)
    torch.manual_seed(81851)
    nets = [Net(i).eval() for i in range(12)]
    report, detail = summarize("local", rows, nets)
    assert len(detail) == 5 * report["paired"] > 0
    json.dumps(report, allow_nan=False)
    a = report["families"]["ambas"]
    assert a["matched"] is not None and a["persistence"] is not None
    # Exact extrapolation, then a single jump. No error may appear before maturity.
    jump = torch.zeros(1, 38, 13, 3)
    jump[:, 9:] = 5.0
    errors = compare(jump, jump[..., None, None].expand(-1, -1, -1, -1, 3, 2))
    for i, h in enumerate(HORIZONS):
        periods = torch.where(errors[0, :, i, 0] > 0)[0].tolist()
        assert periods == list(range(9, 9 + h))
    print("Pruebas de prefijo y vencimiento superadas en ajuste 3650001.")


def run():
    from inferir81 import device, load

    nets = load(device())
    assert [n.family for n in nets] == [i // 3 for i in range(12)]
    results = {}
    detail = []
    for group in ("prueba", "testigo"):
        rows = json.loads((HOME / (group + ".json")).read_text())
        assert len(rows) == 360
        results[group], cases = summarize(group, rows, nets)
        detail.extend(cases)
    (ROOT / "Comparacion.json").write_text(
        json.dumps(results, indent=1, allow_nan=False) + "\n"
    )
    with (ROOT / "Pares.csv").open("w") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for row in detail for k in row))
        )
        w.writeheader()
        w.writerows(detail)


if __name__ == "__main__":
    torch.set_num_threads(2)
    parser = argparse.ArgumentParser()
    parser.add_argument("--prueba-local", action="store_true")
    if parser.parse_args().prueba_local:
        test()
    else:
        run()
