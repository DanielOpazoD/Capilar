"""Auditoría pareada de 82B, primer anuncio desde el perfil y lector híbrido 83."""

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from . import pares82 as old
else:
    import pares82 as old

ROOT = Path(__file__).resolve().parent
TRACKS = {"82B": "base", "83": "event", "online": "online"}
ARMS = old.ARMS
EPS = old.EPS


def summary(data):
    x = sorted(data)
    return dict(
        n=len(x),
        mean=old.ratio(math.fsum(x), len(x)),
        median=old.quantile(x, 0.50),
        p90=old.quantile(x, 0.90),
        maximum=max(x, default=None),
    )


def classify(r, k):
    e = r[k]
    a = old.score(r, e)
    a.update(elapsed=None, delay=None, clockError=None, future=False)
    if not e:
        return a
    elapsed = e["at"] - r["start"]
    a.update(elapsed=elapsed, future=e["at"] + EPS < e["onset"] + e["t90"])
    if r["T"] is not None:
        a.update(delay=elapsed - r["T"], clockError=e["t90"] - r["T"])
    return a


def flags(rows, k, f):
    return {r["key"] for r in rows if r[k][f]}


def risk(rows, k):
    """Cada clip contribuye a lo sumo una vez en cada plazo acumulado."""
    s = [r[k] for r in rows]
    controls = sum(r["T"] is None for r in rows)
    crossings = len(rows) - controls
    fp = flags(rows, k, "fp")
    ref = flags(rows, "82B", "fp")
    early = flags(rows, k, "early")
    sums = defaultdict(list)
    for r in rows:
        sums[(r["arm"], r["seed"])].append(r)
    # Conserva todos los vídeos de la mano, incluidas sus intervenciones ópticas.
    units = []
    for (arm, seed), members in sums.items():
        keys = {r["key"] for r in members}
        units.append(
            (
                arm,
                seed,
                (
                    1,
                    int(bool(keys & fp)),
                    int(bool(keys & (fp - ref))),
                    int(bool(keys & early)),
                ),
            )
        )
    rates = ("anyFP", "anyNewFP", "anyEarly")
    ci, _ = old.bootstrap(units, rates, "pairs")
    hand = {m: sum(v[i] for _, _, v in units) for i, m in enumerate(rates, 1)}
    n = len(units)
    hands = dict(
        n=n,
        counts=hand,
        rates={m: old.ratio(c, n) for m, c in hand.items()},
        ci=ci,
        upper95IfZero={
            m: 1 - 0.05 ** (1 / n) if n and not c else None for m, c in hand.items()
        },
    )

    def counts(q):
        seen = [a for a in s if a["emitted"] and a["elapsed"] <= q + EPS]
        false = sum(a["fp"] for a in seen)
        before = sum(a["early"] for a in seen)
        return dict(
            emitted=len(seen),
            fp=false,
            early=before,
            false_control=false - before,
            valid=len(seen) - false,
            hit=sum(a["hit"] for a in seen),
            falseControlRate=old.ratio(false - before, controls),
            earlyRate=old.ratio(before, crossings),
        )

    p = counts(math.inf)
    p.update(
        hands=hands,
        total=len(rows),
        crossings=crossings,
        controls=controls,
        newFPs=sorted(fp - ref),
        sharedFPs=sorted(fp & ref),
        recoveredFPs=sorted(ref - fp),
        earlyKeys=sorted(early),
        firstAfter10=p["emitted"] - counts(10.0)["emitted"],
        issuedBeforeRetraction=sum(a["emitted"] and a["elapsed"] < -EPS for a in s),
        clockBeyondObservation=sum(a["future"] for a in s),
        cumulative=[dict(seconds=j / 4, **counts(j / 4)) for j in range(1, 41)],
        elapsed=summary(a["elapsed"] for a in s if a["emitted"]),
        leadWhenEarly=summary(-a["delay"] for a in s if a["early"]),
        absErrorWhenEarly=summary(abs(a["clockError"]) for a in s if a["early"]),
        delayWhenValid=summary(a["delay"] for a in s if a["valid"]),
        underestimatedByHalfSecond=sum(
            a["valid"] and a["clockError"] <= -0.50 for a in s
        ),
        overestimatedByHalfSecond=sum(
            a["valid"] and a["clockError"] >= 0.50 for a in s
        ),
    )
    return p


def reasons(rows, k):
    absent = [r for r in rows if not r[k]["emitted"]]

    def explain(items):
        return dict(Counter(str(r["reason"] or "sin motivo registrado") for r in items))

    return dict(
        abstentions=len(absent),
        all=explain(absent),
        crossings=explain([r for r in absent if r["T"] is not None]),
        controls=explain([r for r in absent if r["T"] is None]),
        slow=explain([r for r in absent if (r["T"] or 0) >= 6]),
        bands={
            str(lo): explain([r for r in absent if r["T"] and lo <= r["T"] < hi])
            for lo, hi in old.BANDS
        },
    )


def gain_loss(rows, k, paired):
    """Proporción que gana o pierde aciertos. Cada par tiene el mismo peso."""
    units = []
    for pair in rows:
        first = pair[0]
        a = all(r["82B"]["hit"] for r in pair)
        b = all(r[k]["hit"] for r in pair)
        units.append(
            (first["arm"], first["seed"], (1, int(b and not a), int(a and not b)))
        )
    metrics = ("gainRate", "lossRate")
    ci, _ = old.bootstrap(units, metrics, "pairs")
    n = len(units)
    return dict(
        denominator="pairs" if paired else "crossings",
        n=n,
        ci=ci,
        **{
            m: old.ratio(sum(v[i] for _, _, v in units), n)
            for i, m in enumerate(metrics, 1)
        },
    )


def translated(data, live):
    """Solo renombrar claves del auditor preservado, nunca identificadores de videos."""
    names = {
        "81": "82B",
        "82": "online" if live else "83",
        "commonMAE81": "commonMAE82B",
        "commonMAE82": "commonMAEOnline" if live else "commonMAE83",
    }
    return {names.get(k, k): v for k, v in data.items()}


def merge(base, live):
    if "81" in base and "82" in base:
        b = translated(base, False)
        on = translated(live, True)
        b["online"] = on.pop("online")
        on.pop("82B")
        b["onlineComparison"] = on
        return b
    return {k: merge(d, live[k]) if isinstance(d, dict) else d for k, d in base.items()}


def group(rows):
    pairs = []
    hands = defaultdict(dict)
    for r in rows:
        hands[r["seed"]][r["slot"]] = r
    for h in hands.values():
        pairs.extend((h[a], h[b]) for a, b in old.PAIRS)
    ranges = dict(total=(0, 10), fast=(0, 4), long=(4, 10), slow=(6, 10))
    ranges.update({str(lo): (lo, hi) for lo, hi in old.BANDS})
    gains = {}
    for band, (lo, hi) in ranges.items():
        paired = [p for p in pairs if lo <= p[0]["T"] < hi]
        single = [(r,) for p in paired for r in p]
        gains[band] = {
            k: {
                "pairs": gain_loss(paired, k, True),
                "clips": gain_loss(single, k, False),
            }
            for k in ("83", "online")
        }
    risk_data = {k: risk(rows, k) for k in TRACKS}
    a, b, c = (set(risk_data[k]["newFPs"] + risk_data[k]["sharedFPs"]) for k in TRACKS)
    risk_data.update(
        sharedAll=sorted(a & b & c),
        onlineOnly=sorted(c - a - b),
        onlineAbsentInFinal=sorted(c - b),
        sharedOnlineAndFinal=sorted(b & c),
        finalAbsentInOnline=sorted(b - c),
    )
    reason = {k: reasons(rows, k) for k in ("83", "online")}
    return risk_data, reason, gains


def audit(rows, expected=None):
    """La CLI requiere 48 manos por brazo. expected=None permite micropruebas."""
    original = old.audit(rows)
    if expected is not None:
        for arm in ARMS:
            old.need(
                original[arm]["hands"] == expected,
                f"Número de manos incorrecto en {arm}",
            )
    live = old.audit([dict(r, event=r["online"]) for r in rows])
    out = merge(original, live)
    scored = []
    for r in sorted(rows, key=lambda v: (str(v["seed"]), v["slot"])):
        old.need("reason" in r, "Falta el campo reason")
        scored.append({**r, **{k: classify(r, v) for k, v in TRACKS.items()}})
    for label in ("global", *ARMS):
        subset = (
            scored if label == "global" else [r for r in scored if r["arm"] == label]
        )
        risk_data, reason, gains = group(subset)
        for k in TRACKS:
            for m in ("fp", "false_control", "emitted", "early", "valid", "hit"):
                old.need(
                    risk_data[k][m] == out[label]["all"][k][m],
                    f"{k} inconsistente en {m}",
                )
        out[label].update(risk=risk_data, reason=reason, gainLoss=gains)
    main = out["global"]
    out["sharedFPs"] = main["risk"]["83"]["sharedFPs"]
    out["onlineNewFPs"] = main["risk"]["online"]["newFPs"]
    out["onlineSharedFPs"] = main["risk"]["online"]["sharedFPs"]
    out["risk"] = main["risk"]
    out["reason"] = main["reason"]
    out["gainLoss"] = main["gainLoss"]
    return out


if __name__ == "__main__":
    rows = json.loads((ROOT.parent / "Lecturas.json").read_text())
    report = audit(rows, expected=48)
    (ROOT / "Pares.json").write_text(
        json.dumps(report, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
    )
