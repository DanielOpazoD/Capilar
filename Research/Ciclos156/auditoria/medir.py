"""Auditoría autocontenida de las rondas 108–113. Convenciones de Capilar 85."""

import argparse
import hashlib
import json
import math
import random
from collections import defaultdict
from functools import lru_cache
from itertools import repeat
from operator import add, mul
from pathlib import Path

DRAWS = 10000
TRACKS = ("base", "event", "anchor", "origin")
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
        future=announced and e["at"] + EPS < e["onset"] + e["t90"],
        over10=announced and e["at"] > row["start"] + 10 + EPS,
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
        need(
            type(r["seed"]) in (int, str) and str(r["seed"]),
            f"Semilla inválida en {key}",
        )
        hand = hands[r["seed"]]
        need(s not in hand, f"Posición duplicada en {key}")
        hand[s] = {**r, **{k: score(r, r[k]) for k in TRACKS}}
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
    need(
        len({str(s) for s in hands}) == len(hands), "Semilla representada con dos tipos"
    )
    return [hands[s] for s in sorted(hands, key=str)]


@lru_cache(maxsize=128)
def weights(arm, n):
    """Cada columna conserva la multiplicidad de una mano en los sorteos del brazo."""
    rng = random.Random(840703 + 1000 * ARMS.index(arm) + n)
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
        firstAfter10=sum(v["over10"] for v in s),
        clockBeyondObservation=sum(v["future"] for v in s),
        fpKeys=[r["key"] for r in rows if r[k]["fp"]],
        earlyKeys=[r["key"] for r in rows if r[k]["early"]],
    )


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


def changes(rows, criterion):
    gain = []
    loss = []
    for key, a, b in rows:
        if b[criterion] and not a[criterion]:
            gain.append(key)
        if a[criterion] and not b[criterion]:
            loss.append(key)
    return gain, loss


def clips(rows):
    out = {k: summary(rows, k) for k in TRACKS}
    out["hands"] = len({r["seed"] for r in rows})
    previous = out["base"]
    event = out["event"]
    scores = [(r["key"], r["base"], r["event"]) for r in rows]
    for criterion, up, down in [
        ("valid", "added", "dropped"),
        ("hit", "gains", "losses"),
    ]:
        gain, loss = changes(scores, criterion)
        out[up] = len(gain)
        out[down] = len(loss)
        if criterion == "hit":
            out["gainKeys"] = gain
            out["lossKeys"] = loss
    shared = [(a, b) for key, a, b in scores if a["valid"] and b["valid"]]
    out.update(
        common=len(shared),
        revised=sum(abs(a["t"] - b["t"]) > EPS for a, b in shared),
        commonMAEBase=ratio(math.fsum(a["error"] for a, b in shared), len(shared)),
        commonMAEEvent=ratio(math.fsum(b["error"] for a, b in shared), len(shared)),
    )
    for name, suffix in [("base", ""), ("anchor", "Anchor"), ("origin", "Origin")]:
        a, b = set(out[name]["fpKeys"]), set(event["fpKeys"])
        out["newFPs" + suffix] = sorted(b - a)
        out["newfp" + suffix] = len(b - a)
        out["sharedFPs" + suffix] = sorted(a & b)
        out["recoveredFPs" + suffix] = sorted(a - b)
    out["delta"] = {
        k: diff(previous[k], event[k])
        for k in ("valid", "hit", "coverage", "yield_hits", "precision", "mae", "fp")
    }
    return out


def paired(pairs):
    n = len(pairs)
    vals = {k: [pair_data(pair, k) for pair in pairs] for k in TRACKS}
    out = dict(n=n, hands=len({p[0]["seed"] for p in pairs}))
    rates = ("bothHit", "bothValid", "stableHit")
    for k, a in vals.items():
        d = {
            name: sum(r[name] for r in a)
            for name in (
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
        signed = [r["dt"] for r in a if r["common"]]
        absolute = sorted(abs(v) for v in signed)
        d.update(
            n=n,
            max=max(absolute, default=None),
            median=quantile(absolute, 0.5),
            signedMean=ratio(math.fsum(signed), len(signed)),
            meanAbsolute=ratio(math.fsum(absolute), len(absolute)),
            shiftRate=ratio(d["shift"], len(absolute)),
        )
        for name in rates:
            d[name + "Rate"] = ratio(d[name], n)
        out[k] = d
    scores = [
        (p[0]["key"], a, b) for p, a, b in zip(pairs, vals["base"], vals["event"])
    ]
    gains, losses = changes(scores, "bothHit")
    out.update(gains=len(gains), losses=len(losses), gainKeys=gains, lossKeys=losses)
    out["delta"] = {
        k: diff(out["base"][k], out["event"][k])
        for name in rates
        for k in (name, name + "Rate")
    }
    return out


def bands(rows, pairs):
    b, p = {}, {}
    for lo, hi in BANDS:
        b[str(lo)] = clips([r for r in rows if r["T"] and lo <= r["T"] < hi])
        p[str(lo)] = paired([r for r in pairs if lo <= r[0]["T"] < hi])
    return b, p


def totals(rows, pairs):
    """Contribuciones por mano completa. Cada posición es aditiva."""
    arms = defaultdict(dict)
    for r in rows:
        if r["T"] is None:
            continue
        v = arms[r["arm"]].setdefault(r["seed"], [0] * 15)
        a, b = r["base"], r["event"]
        v[0] += 1
        v[1] += a["valid"]
        v[2] += b["valid"]
        v[3] += a["hit"]
        v[4] += b["hit"]
        v[5] += a["error"] or 0.0
        v[6] += b["error"] or 0.0
        v[7] += b["hit"] and not a["hit"]
        v[8] += a["hit"] and not b["hit"]
    for pair in pairs:
        r = pair[0]
        v = arms[r["arm"]][r["seed"]]
        a, b = pair_data(pair, "base"), pair_data(pair, "event")
        v[9] += 1
        v[10] += b["bothHit"] - a["bothHit"]
        v[11] += b["bothValid"] - a["bothValid"]
        v[12] += b["stableHit"] - a["stableHit"]
        v[13] += b["bothHit"] and not a["bothHit"]
        v[14] += a["bothHit"] and not b["bothHit"]
    summed = None
    for arm in sorted(arms):
        items = list(draws(arm, list(arms[arm].values())))
        summed = (
            items
            if summed is None
            else [list(map(add, a, b)) for a, b in zip(summed, items)]
        )
    return summed or [[] for _ in range(15)]


def intervals(rows, pairs, cl, pa):
    """Diferencias pareadas por mano y brazo. Se conservan las abstenciones."""
    x = totals(rows, pairs)

    def save(dest, name, vals):
        a = sorted(vals)
        dest.setdefault("ci", {})[name] = (
            [quantile(a, 0.025), quantile(a, 0.975)] if a else None
        )
        dest.setdefault("usableDraws", {})[name] = len(a)

    for k, i in [("coverage", 1), ("yield_hits", 3)]:
        save(cl, k, ((b - a) / n for n, a, b in zip(x[0], x[i], x[i + 1]) if n))
    for k, i in [("precision", 3), ("mae", 5)]:
        save(
            cl,
            k,
            (
                b / v - a / u
                for a, b, u, v in zip(x[i], x[i + 1], x[1], x[2])
                if u and v
            ),
        )
    for k, i in [("gainRate", 7), ("lossRate", 8)]:
        save(cl, k, (a / n for n, a in zip(x[0], x[i]) if n))
    for k, i in [
        ("bothHitRate", 10),
        ("bothValidRate", 11),
        ("stableHitRate", 12),
        ("gainRate", 13),
        ("lossRate", 14),
    ]:
        save(pa, k, (a / n for n, a in zip(x[9], x[i]) if n))


def risk(rows):
    """Un solo resultado binario por mano. Un límite superior depende de independencia."""
    n = len({r["seed"] for r in rows})

    def count(test):
        m = len({r["seed"] for r in rows if test(r)})
        return dict(
            handsWithEvent=m,
            hands=n,
            rate=ratio(m, n),
            upper95IfZero=1 - 0.05 ** (1 / n) if n and not m else None,
        )

    return {
        "anyFP": {k: count(lambda r: r[k]["fp"]) for k in TRACKS},
        "anyNewFP": {
            k: count(lambda r: r["event"]["fp"] and not r[k]["fp"])
            for k in ("base", "anchor")
        },
        "anyEarly": {k: count(lambda r: r[k]["early"]) for k in TRACKS},
    }


def block(hands, full=False):
    rows = [h[s] for h in hands for s in range(10)]
    pairs = [(h[a], h[b]) for h in hands for a, b in PAIRS]
    out = dict(hands=len(hands), paired={}, risk=risk(rows))
    for name, lo, hi in [
        ("all", 0, 10),
        ("slow", 6, 10),
        ("fast", 0, 4),
        ("long", 4, 10),
    ]:
        sel = (
            rows if name == "all" else [r for r in rows if r["T"] and lo <= r["T"] < hi]
        )
        ps = [p for p in pairs if lo <= p[0]["T"] < hi]
        group = clips(sel)
        pp = paired(ps)
        if name in ("all", "slow") or full:
            intervals(sel, ps, group, pp)
            if full and name in ("all", "slow"):
                # El comparador congelado puede diferir del campeón inmediatamente anterior.
                if any(r["anchor"] != r["base"] for r in sel):
                    swapped = {r["key"]: dict(r, base=r["anchor"]) for r in sel}
                    against, paired_against = {}, {}
                    intervals(
                        list(swapped.values()),
                        [(swapped[a["key"]], swapped[b["key"]]) for a, b in ps],
                        against,
                        paired_against,
                    )
                else:
                    against, paired_against = group, pp
                for dest, src in ((group, against), (pp, paired_against)):
                    dest["ciVs85"] = src["ci"]
                    dest["usableDrawsVs85"] = src["usableDraws"]
        out[name] = group
        out["paired"]["total" if name == "all" else name] = pp
    out["bands"], out["pairedBands"] = bands(rows, pairs)
    out["slots"] = {str(s): clips([h[s] for h in hands]) for s in range(10)}
    out["original"] = clips([r for r in rows if r["slot"] < 6])
    out["optical"] = clips([r for r in rows if r["slot"] >= 8])
    out["rebound"] = clips([r for r in rows if r["slot"] in (6, 7)])
    return out


def gate(b, ref="base"):
    """Una mejora global estricta. La seguridad se contrasta con las tres referencias."""
    all_rows = b["all"]
    checks = {
        "noNewVsBase": not all_rows["newFPs"],
        "noNewVs82B": not all_rows["newFPsOrigin"],
        "noNewVs85": not all_rows["newFPsAnchor"],
    }
    missing = []
    for name, p in [("all", "total"), ("slow", "slow")]:
        a, e = b[name][ref], b[name]["event"]
        pair = b["paired"][p]
        for k in (ref, "event"):
            if not b[name][k]["crossings"]:
                missing.append(f"{name}.{k}.crossings")
            if not b[name][k]["valid"]:
                missing.append(f"{name}.{k}.valid")
        if not pair["n"]:
            missing.append(f"{name}.pairs")
        checks[name + ".denominator"] = not any(
            k.startswith(name + ".") for k in missing
        )
        for m in ("valid", "hit", "precision", "mae"):
            checks[name + "." + m] = (
                a[m] is not None
                and e[m] is not None
                and (e[m] <= a[m] if m == "mae" else e[m] >= a[m])
            )
        checks[name + ".bothHit"] = pair["event"]["bothHit"] >= pair[ref]["bothHit"]
    a, e = all_rows[ref], all_rows["event"]
    strict = {
        "fp": e["fp"] < a["fp"],
        "valid": e["valid"] > a["valid"],
        "hit": e["hit"] > a["hit"],
        "mae": e["mae"] is not None
        and a["mae"] is not None
        and e["mae"] < a["mae"] - 1e-12,
    }
    checks["strictGlobal"] = any(strict.values())
    return {
        "pass": all(checks.values()),
        "comparedTo": ref,
        "checks": checks,
        "failed": [k for k, v in checks.items() if not v],
        "strict": strict,
        "missingDenominators": missing,
        "nonInferior": all(v for k, v in checks.items() if k != "strictGlobal"),
    }


def audit(rows, check_size=True):
    hands = validate(rows)
    sub = {k: [h for h in hands if h[0]["arm"] == k] for k in ARMS}
    if check_size:
        need(len(rows) in (480, 960), "Se requieren 480 o 960 lecturas.")
        need(
            all(len(v) * 2 == len(hands) for v in sub.values()),
            "Brazos desequilibrados.",
        )
    out = {"global": block(hands, True), **{k: block(v) for k, v in sub.items()}}
    main = out["global"]
    flat = [h[s] for h in hands for s in range(10)]
    for k in ("glove", "camera"):
        out[k] = {
            str(v).lower(): clips([r for r in flat if r[k] == v])
            for v in sorted({r[k] for r in flat}, key=str)
        }
    for k in (
        "newFPs",
        "newFPsAnchor",
        "sharedFPs",
        "sharedFPsAnchor",
        "recoveredFPs",
        "recoveredFPsAnchor",
    ):
        out[k] = main["all"][k]
    out["draws"] = DRAWS
    out["handsWithNewFP"] = main["risk"]["anyNewFP"]["base"]["handsWithEvent"]
    out["handsWithNewFPAnchor"] = main["risk"]["anyNewFP"]["anchor"]["handsWithEvent"]
    out["gainedHits"] = main["all"]["gainKeys"]
    out["lostHits"] = main["all"]["lossKeys"]
    out["gate"] = gate(main)
    out["pass"] = out["gate"]["pass"]
    out["vs85"] = gate(main, "anchor")
    checks = {k: gate(out[k]) for k in ARMS}
    out["replication"] = {
        **checks,
        "pass": out["pass"] and all(g["pass"] for g in checks.values()),
        "noRegressionBoth": all(g["nonInferior"] for g in checks.values()),
        "vs85": {k: gate(out[k], "anchor") for k in ARMS},
    }
    return out


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("input", type=Path)
    args.add_argument("output", type=Path)
    a = args.parse_args()
    need(a.input.resolve() != a.output.resolve(), "La entrada debe conservarse.")
    raw = a.input.read_bytes()
    result = audit(json.loads(raw))
    result["sha256"] = hashlib.sha256(raw).hexdigest()
    tmp = a.output.with_suffix(a.output.suffix + ".tmp")
    tmp.write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=1) + "\n"
    )
    tmp.replace(a.output)
    print(
        json.dumps(
            {
                "pass": result["pass"],
                "failed": result["gate"]["failed"],
                "replication": result["replication"]["pass"],
            }
        )
    )


if __name__ == "__main__":
    main()
