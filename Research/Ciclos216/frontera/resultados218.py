"""Vincular el puntaje ciego a la pérdida contrafactual y remuestrear manos completas."""

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "Ciclos210/frontera"
WORK = HERE.parents[2] / "build/ciclos216/frontera"
GROUPS = ("frontera", "fina", "fuerte")
MARGINS = (250, 0, 125, 500, 1000, 2000, None)


def read(p):
    return json.loads(p.read_text())


def store(p, value):
    if p.exists():
        if read(p) != value:
            raise ValueError(f"Resultado distinto del publicado en {p.name}")
    else:
        p.write_text(
            json.dumps(value, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
        )


def score(counts):
    if isinstance(counts, str):
        assert counts in ("cadencia", "duración", "sin bloques")
        return None
    assert len(counts) == 3 and all(0 <= a <= b and b > 0 for a, b in counts)
    return sum(a / b for a, b in counts) / 3


def combine(batch, scenes):
    data = read(WORK / f"resultados{batch}.json")
    keys = {clip["key"] for scene in scenes for clip in scene["clips"]}
    assert set(data) == set(GROUPS) and all(
        set(results) == keys for results in data.values()
    )
    entries = []
    for s in scenes:
        row = {"seed": s["seed"]}
        for g in GROUPS:
            row[g] = []
            for clip in s["clips"]:
                obs = data[g][clip["key"]]
                counts = obs.get("counts", obs.get("reason"))
                q = score(counts)
                assert (
                    q == obs["score"]
                    and (None if q is None else q >= 0.5) == obs["alert"]
                )
                row[g].append(counts)
        entries.append(row)
    return entries


def check(scenes, entries):
    assert len(scenes) == len(entries)
    digest = {}
    for s, row in zip(scenes, entries):
        assert s["seed"] == row["seed"]
        for g in GROUPS:
            copies = s["copies"][g]
            assert len(row[g]) == 4
            for d, c in zip(copies["sha"], row[g]):
                assert digest.setdefault(d, c) == c
                score(c)
            for k, f in copies["first"].items():
                if f is None:
                    assert row[g][int(k[0])] == row[g][int(k[1])]


def lost(scene, group, ms):
    end = scene["k0"] + (300 if ms is None else int((scene["T"] + ms / 1000) * 30))
    assert end <= scene["k0"] + 300
    first = scene["copies"][group]["first"]
    return any(first[k] is None or first[k] > end for k in ("01", "02", "03"))


def auc(positive, negative, replicates):
    """Mann–Whitney. Los pesos de cada mano son idénticos para todas sus tomas."""
    if not positive or not negative:
        return None
    n = replicates.shape[1]
    p, a = zip(*positive)
    q, b = zip(*negative)
    delta = np.subtract.outer(a, b)
    wins = (delta > 0).astype(float) + 0.5 * (delta == 0)
    matrix = np.zeros((n, n))
    np.add.at(matrix, (np.array(p)[:, None], np.array(q)[None, :]), wins)
    area = wins.mean()
    total = (replicates @ np.bincount(p, minlength=n)) * (
        replicates @ np.bincount(q, minlength=n)
    )
    numerator = ((replicates @ matrix) * replicates).sum(1)
    ok = total > 0
    samples = numerator[ok] / total[ok]
    low, high = np.quantile(samples, [0.025, 0.975])
    return {
        "area": float(area),
        "p025": float(low),
        "p975": float(high),
        "validResamples": int(ok.sum()),
    }


def contrast(samples, replicates):
    pos = [(i, q) for i, q, y in samples if q is not None and y]
    neg = [(i, q) for i, q, y in samples if q is not None and not y]
    tp = sum(q >= 0.5 for i, q in pos)
    fp = sum(q >= 0.5 for i, q in neg)
    return {
        "n": len(samples),
        "missing": len(samples) - len(pos) - len(neg),
        "tp": tp,
        "fp": fp,
        "tn": len(neg) - fp,
        "fn": len(pos) - tp,
        "sensitivity": tp / len(pos) if pos else None,
        "specificity": 1.0 - fp / len(neg) if neg else None,
        "medianLoss": float(np.median([q for _, q in pos])) if pos else None,
        "medianDifferent": float(np.median([q for _, q in neg])) if neg else None,
        "auc": auc(pos, neg, replicates),
    }


def outcomes(batch, scenes, entries):
    check(scenes, entries)
    n = len(scenes)
    x = np.random.default_rng([218, batch]).multinomial(n, np.full(n, 1 / n), size=2000)
    results = []
    for ms in MARGINS:
        rec = {"afterMs": ms}
        pooled = []
        for g in GROUPS:
            sample = [
                (i, score(r[g][0]), lost(s, g, ms))
                for i, (s, r) in enumerate(zip(scenes, entries))
            ]
            rec[g] = contrast(sample, x)
            pooled.extend(sample)
        rec["all"] = contrast(pooled, x)
        results.append(rec)
    return results


def errors_by_arm(scenes, entries):
    # Exploración posterior al informe primario. Solo conteos, sin refit ni nuevos cortes.
    rows = {}
    for scene, row in zip(scenes, entries):
        arm = scene["arm"]
        rec = rows.setdefault(arm, {"tp": 0, "tn": 0, "fp": 0, "fn": 0, "missing": 0})
        for group in GROUPS:
            q = score(row[group][0])
            if q is None:
                rec["missing"] += 1
                continue
            loss = lost(scene, group, 250)
            alarm = q >= 0.5
            rec[("t" if loss == alarm else "f") + ("p" if alarm else "n")] += 1
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publicar", action="store_true")
    args = parser.parse_args()
    for batch, src, n in ((210, OLD, 64), (216, HERE, 32)):
        scenes = read(src / "Escenas.json")
        assert len(scenes) == n
        source = HERE / f"Conteos{batch}.json"
        target = HERE / f"Resultados{batch}.json"
        if args.publicar:
            store(source, combine(batch, scenes))
        result = outcomes(batch, scenes, read(source))
        if args.publicar:
            store(target, result)
        assert result == read(target)
        posthoc = errors_by_arm(scenes, read(source))
        more = HERE / f"Exploratorio{batch}.json"
        if args.publicar:
            store(more, posthoc)
        assert posthoc == read(more)
        print(batch, result[0], posthoc)


if __name__ == "__main__":
    main()
