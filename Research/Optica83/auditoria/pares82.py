"""Auditoría externa de Capilar 81 y 82. Solo se necesita la biblioteca estándar."""

import json
import math
import random
from collections import defaultdict
from functools import lru_cache
from itertools import repeat
from operator import add, mul
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DRAWS = 10000
TRACKS = ("81", "82")
ARMS = ("prueba", "testigo")
PAIRS = ((0, 6), (2, 7))
BANDS = ((0, 3), (3, 4), (4, 6), (6, 8), (8, 10.01))
EPS = 1e-7


def need(ok, message):
    if not ok:
        raise ValueError(message)


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def ratio(a, b):
    return a / b if b else None


def diff(a, b):
    return b - a if a is not None and b is not None else None


def quantile(a, p):
    if not a:
        return None
    j = (len(a) - 1) * p
    i = math.floor(j)
    return a[i] + (a[math.ceil(j)] - a[i]) * (j - i)


def score(row, e):
    t = row["T"]
    if e is not None:
        need(
            all(finite(e[k]) for k in ("t90", "at", "onset"))
            and 0 < e["t90"] <= 10
            and 0 <= e["onset"] <= e["at"],
            f"Emisión incoherente en {row['key']}",
        )
    announced = e is not None
    early = announced and t is not None and e["at"] + EPS < row["start"] + t
    valid = announced and t is not None and not early
    error = abs(e["t90"] - t) if valid else None
    return dict(
        emitted=announced,
        valid=valid,
        fp=announced and not valid,
        early=early,
        t=e["t90"] if announced else None,
        hit=valid and error < 0.5,
        error=error,
    )


def validate(rows):
    keys = set()
    hands = defaultdict(dict)
    for r in rows:
        key = r["key"]
        need(
            isinstance(key, str) and key and key not in keys,
            "Identificador duplicado o ausente",
        )
        keys.add(key)
        s = r["slot"]
        need(
            type(s) is int
            and s in range(10)
            and r["arm"] in ARMS
            and type(r["glove"]) is bool,
            f"Estrato incorrecto en {key}",
        )
        need(finite(r["start"]) and r["start"] >= 0, f"Inicio incorrecto en {key}")
        t = r["T"]
        if s in (0, 6):
            need(finite(t) and 1.25 <= t < 4, f"T90 rápido incorrecto en {key}")
        elif s in (2, 7):
            need(finite(t) and 4 <= t <= 9.5, f"T90 largo incorrecto en {key}")
        else:
            need(t is None, f"Control con cruce en {key}")
        hand = hands[r["seed"]]
        need(s not in hand, f"Posición duplicada en {key}")
        hand[s] = {**r, "81": score(r, r["base"]), "82": score(r, r["event"])}
    need(len(hands) > 0, "Sin registros")
    for seed, hand in hands.items():
        need(len(hand) == 10, f"Mano incompleta {seed}")
        for field in ("arm", "camera", "glove"):
            need(
                len({r[field] for r in hand.values()}) == 1,
                f"Cambio de {field} en mano {seed}",
            )
        for a, b in PAIRS:
            need(
                abs(hand[a]["T"] - hand[b]["T"]) < EPS
                and abs(hand[a]["start"] - hand[b]["start"]) < EPS,
                f"Pareja desalineada en mano {seed}",
            )
    return [hands[s] for s in sorted(hands, key=str)]


@lru_cache(maxsize=128)
def weights(arm, n):
    """Cada columna conserva la multiplicidad de una mano en los sorteos del brazo."""
    rng = random.Random(820703 + 1000 * ARMS.index(arm) + n)
    out = [bytearray(DRAWS) if n <= 255 else [0] * DRAWS for _ in range(n)]
    for j in range(DRAWS):
        for i in rng.choices(range(n), k=n):
            out[i][j] += 1
    return out


def draws(arm, rows):
    w = weights(arm, len(rows))
    for col in zip(*rows):
        if min(col) == max(col):
            yield [col[0] * len(col)] * DRAWS
        else:
            amounts = [0] * DRAWS
            for v, c in zip(col, w):
                if v:
                    amounts = list(
                        map(add, amounts, c if v == 1 else map(mul, c, repeat(v)))
                    )
            yield amounts


def bootstrap(data, metrics, kind):
    """Cada vector resume las contribuciones de una película o una pareja."""
    if not data:
        return {k: None for k in metrics}, {k: 0 for k in metrics}
    arms = defaultdict(dict)
    for arm, seed, vec in data:
        if seed in arms[arm]:
            vec = tuple(map(add, vec, arms[arm][seed]))
        arms[arm][seed] = vec
    keys = sorted(arms)
    x = list(draws(keys[0], list(arms[keys[0]].values())))
    for k in keys[1:]:
        x = [list(map(add, a, b)) for a, b in zip(x, draws(k, list(arms[k].values())))]
    intervals = {}
    counts = {}
    for i, key in enumerate(metrics, 1):
        if kind == "clips" and key in ("precision", "mae"):
            p = 5 if key == "precision" else 7
            samples = [
                q / v - a / u
                for a, q, u, v in zip(x[p], x[p + 1], x[3], x[4])
                if u and v
            ]
        else:
            samples = [v / n for v, n in zip(x[i], x[0]) if n]
        samples.sort()
        intervals[key] = (
            [quantile(samples, q) for q in (0.025, 0.975)] if samples else None
        )
        counts[key] = len(samples)
    return intervals, counts


def summary(rows, k):
    s = [r[k] for r in rows]
    t = sum(r["T"] is not None for r in rows)
    errors = sorted(v["error"] for v in s if v["valid"])
    n = len(errors)
    a = sum(v["hit"] for v in s)
    f = sum(v["fp"] for v in s)
    e = sum(v["early"] for v in s)
    return dict(
        total=len(s),
        crossings=t,
        controls=len(s) - t,
        valid=n,
        coverage=ratio(n, t),
        hit=a,
        precision=ratio(a, n),
        yield_hits=ratio(a, t),
        fp=f,
        early=e,
        false_control=f - e,
        mae=ratio(math.fsum(errors), n),
        p90=quantile(errors, 0.9),
        emitted=n + f,
        hitsPerEmission=ratio(a, n + f),
        falseControlRate=ratio(f - e, len(s) - t),
        fpKeys=[r["key"] for r in rows if r[k]["fp"]],
        earlyKeys=[r["key"] for r in rows if r[k]["early"]],
    )


def clips(rows):
    result = {k: summary(rows, k) for k in TRACKS}
    both = [(r["81"], r["82"]) for r in rows if r["81"]["valid"] and r["82"]["valid"]]
    for field, up, down in (
        ("hit", "gains", "losses"),
        ("valid", "added", "dropped"),
        ("fp", "newfp", "recoveredFP"),
    ):
        result[up] = sum(r["82"][field] and not r["81"][field] for r in rows)
        result[down] = sum(r["81"][field] and not r["82"][field] for r in rows)
    result.update(
        common=len(both),
        revised=sum(abs(a["t"] - b["t"]) > EPS for a, b in both),
        commonMAE81=ratio(math.fsum(a["error"] for a, b in both), len(both)),
        commonMAE82=ratio(math.fsum(b["error"] for a, b in both), len(both)),
    )
    metrics = ("coverage", "yield_hits", "precision", "mae")
    result["delta"] = {k: diff(result["81"][k], result["82"][k]) for k in metrics}
    items = []
    for r in rows:
        if r["T"] is None:
            continue
        a, b = r["81"], r["82"]
        vec = (
            1,
            int(b["valid"]) - int(a["valid"]),
            int(b["hit"]) - int(a["hit"]),
            int(a["valid"]),
            int(b["valid"]),
            int(a["hit"]),
            int(b["hit"]),
            a["error"] or 0,
            b["error"] or 0,
        )
        items.append((r["arm"], r["seed"], vec))
    result["ci"], result["usableDraws"] = bootstrap(items, metrics, "clips")
    return result


def pair_data(pair, k):
    a, b = (r[k] for r in pair)
    ok = a["valid"] and b["valid"]
    dt = a["t"] - b["t"] if ok else None
    moved = ok and abs(dt) >= 0.2 - 1.0e-12
    hit = a["hit"] and b["hit"]
    return dict(
        without=a["valid"],
        withRebound=b["valid"],
        hitWithout=a["hit"],
        hitWith=b["hit"],
        bothHit=hit,
        common=ok,
        bothValid=ok,
        shift=moved,
        stableHit=hit and not moved,
        lostWhenRemoved=b["hit"] and not a["hit"],
        gainedWhenRemoved=a["hit"] and not b["hit"],
        changed=a["valid"] != b["valid"],
        changedEmission=a["emitted"] != b["emitted"],
        dt=dt,
    )


def paired(rows):
    vals = {k: [pair_data(pair, k) for pair in rows] for k in TRACKS}
    n = len(rows)
    output = dict(n=n)
    metrics = ("bothHit", "bothValid", "stableHit")
    rates = tuple(k + "Rate" for k in metrics)
    for k, a in vals.items():
        out = {
            f: sum(m[f] for m in a)
            for f in (
                "without",
                "withRebound",
                "hitWithout",
                "hitWith",
                "common",
                "changed",
                "changedEmission",
                "bothValid",
                "shift",
                "bothHit",
                "stableHit",
                "lostWhenRemoved",
                "gainedWhenRemoved",
            )
        }
        signed = [m["dt"] for m in a if m["common"]]
        absolute = sorted(abs(d) for d in signed)
        out.update(
            n=n,
            max=max(absolute, default=None),
            median=quantile(absolute, 0.5),
            signedMean=ratio(math.fsum(signed), len(signed)),
            meanAbsolute=ratio(math.fsum(absolute), len(absolute)),
            shiftRate=ratio(out["shift"], len(absolute)),
            bothHitRate=ratio(out["bothHit"], n),
            bothValidRate=ratio(out["bothValid"], n),
            stableHitRate=ratio(out["stableHit"], n),
        )
        output[k] = out
    z = list(zip(vals["81"], vals["82"]))
    output["gainKeys"] = [
        rows[i][0]["key"]
        for i, (a, b) in enumerate(z)
        if b["bothHit"] and not a["bothHit"]
    ]
    output["lossKeys"] = [
        rows[i][0]["key"]
        for i, (a, b) in enumerate(z)
        if a["bothHit"] and not b["bothHit"]
    ]
    output.update(gains=len(output["gainKeys"]), losses=len(output["lossKeys"]))
    output["delta"] = {k: diff(output["81"][k], output["82"][k]) for k in rates}
    items = [
        (r["arm"], r["seed"], (1, *(int(b[k]) - int(a[k]) for k in metrics)))
        for (r, _), (a, b) in zip(rows, z)
    ]
    output["ci"], output["usableDraws"] = bootstrap(items, rates, "pairs")
    return output


def block(hands):
    rows = [h[s] for h in hands for s in range(10)]
    pairs = [(h[a], h[b]) for h in hands for a, b in PAIRS]
    out = {
        "all": clips(rows),
        "original": clips([r for r in rows if r["slot"] < 6]),
        "rebound": clips([r for r in rows if r["slot"] in (6, 7)]),
        "optical": clips([r for r in rows if r["slot"] >= 8]),
        "paired": {"total": paired(pairs)},
        "hands": len(hands),
    }
    for k, lo, hi in [("fast", 0, 4), ("long", 4, 10), ("slow", 6, 10)]:
        selected = [r for r in rows if r["T"] and lo <= r["T"] < hi]
        out[k] = clips(selected)
        out[k + "Original"] = clips([r for r in selected if r["slot"] < 6])
        out["paired"][k] = paired([p for p in pairs if lo <= p[0]["T"] < hi])
    out["bands"] = {
        str(lo): clips([r for r in rows if r["T"] and lo <= r["T"] < hi])
        for lo, hi in BANDS
    }
    out["pairedBands"] = {
        str(lo): paired([p for p in pairs if lo <= p[0]["T"] < hi]) for lo, hi in BANDS
    }
    out["slots"] = {str(s): clips([h[s] for h in hands]) for s in range(10)}
    return out


def audit(rows):
    hands = validate(rows)
    out = {"global": block(hands), "draws": DRAWS}
    for arm in ARMS:
        out[arm] = block([h for h in hands if h[0]["arm"] == arm])
    for k in ("bands", "slots", "pairedBands"):
        out[k] = out["global"][k]
    rows = [h[s] for h in hands for s in range(10)]
    for field in ("camera", "glove"):
        out[field] = {
            str(v).lower(): clips([r for r in rows if r[field] == v])
            for v in sorted({r[field] for r in rows}, key=str)
        }
    for field, up, down in (
        ("hit", "gainedHits", "lostHits"),
        ("fp", "newFPs", "recoveredFPs"),
        ("early", "newEarly", "recoveredEarly"),
    ):
        out[up] = [r["key"] for r in rows if r["82"][field] and not r["81"][field]]
        out[down] = [r["key"] for r in rows if r["81"][field] and not r["82"][field]]
    new = set(out["newFPs"])
    out["handsWithNewFP"] = len({r["seed"] for r in rows if r["key"] in new})
    return out


if __name__ == "__main__":
    data = audit(json.loads((ROOT.parent / "Lecturas.json").read_text()))
    (ROOT / "Pares.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )
