"""Rendimiento por distribución, por mano y por codificación, con control de tendencia central."""

from collections import Counter, defaultdict
import json
import numpy as np
from metricas490 import compare, split, intervals, mark, band, auc, TAGS
from rutas496 import HERE
from incertidumbre495 import LABELS

BASE = ("478R", "484R", "486", "489T", "490", "centro")
PRIOR = ("448", "454", "460", "466", "466S", "472R", "478R", "484R", "489T", "490")
METHODS = (*BASE, "496T", "496")
OMIT = dict(
    sinVentanas="window",
    sinDoble="network",
    sinCalibrar="risk",
    sinTejido="tissue",
    sinAmpliar="expand",
    sinVeto="veto",
    sinAjuste="adjust",
)


def errors(rows, k, ref):
    got, lost, details = Counter(), Counter(), []
    for r in rows:
        p, q = mark(r, r[ref]), mark(r, r[k])
        if q["point"] and p["point"]:
            delta = q["error"] - p["error"]
            got["mejor" if delta < -1e-6 else "peor" if delta > 1e-6 else "igual"] += 1
        fields = ("useful", "fp", "wrong", "point", "emitted", "hit", "correctLong")
        for field in fields:
            got[field] += int(q[field] > p[field])
            lost[field] += int(p[field] > q[field])
        if p["fp"] or q["fp"] or any(q[f] != p[f] for f in fields):
            details.append(
                {
                    a: r[a]
                    for a in (
                        "tag",
                        "seed",
                        "key",
                        "T",
                        "case",
                        "crf",
                        "limit",
                        ref,
                        k,
                        "reason",
                    )
                }
            )
    return dict(gain=dict(got), loss=dict(lost), changed=details)


def risk_report(rows):
    classes = defaultdict(list)
    hands = defaultdict(list)
    intervals = defaultdict(list)
    stats = Counter()
    widths = []
    scores = []
    for r in rows:
        if not r["valid"]:
            continue
        d = r["risk"]
        k = 0 if not r["T"] else 1 + int(r["T"] >= 8)
        opt = d["options"]
        right = LABELS[k] in opt
        classes[LABELS[k]].append(right)
        hands[r["seed"], k].append(right)
        stats["options" + str(len(opt))] += 1
        if len(opt) == 1:
            stats["singletonErrors"] += int(not right)
        if r["T"]:
            intervals[r["seed"]].append(d["low"] <= r["T"] <= d["high"])
            widths.append(d["high"] - d["low"])
            if band(r):
                scores.append((d["late"] - int(k == 2)) ** 2)
    counts = {}
    for i, name in enumerate(LABELS):
        groups = [v for (seed, j), v in hands.items() if j == i]
        counts[name] = dict(
            files=len(classes[name]),
            covered=sum(classes[name]),
            hands=len(groups),
            coveredHands=sum(map(all, groups)),
        )
    return dict(
        classes=counts,
        choices=dict(stats),
        interval=dict(
            files=len(widths),
            covered=sum(map(sum, intervals.values())),
            hands=len(intervals),
            coveredHands=sum(map(all, intervals.values())),
            meanWidth=float(np.mean(widths)) if widths else None,
        ),
        brierSideBand=float(np.mean(scores)) if scores else None,
    )


def nets(rows):
    valid = [r for r in rows if r["valid"]]
    target = [r for r in valid if band(r)]
    active = [r for r in valid if r["T"]]
    out = {}
    for name in ("clock", "natural", "balanced", "fast", "slow", "dual", "risk"):

        def get(r, k):
            src = (
                r[name]
                if name in ("clock", "dual", "risk")
                else r["dual"]["arms"][name]
            )
            return src[k]

        event = auc([bool(r["T"]) for r in valid], [get(r, "event") for r in valid])
        side = auc([r["T"] >= 8 for r in target], [get(r, "late") for r in target])
        d = out[name] = dict(event=event, side=side)
        if name != "risk":
            for k, s in [
                ("all", active),
                ("band", target),
                ("out", [r for r in active if not band(r)]),
            ]:
                delta = np.array([get(r, "point") - r["T"] for r in s])
                d[k] = dict(
                    n=len(s), mae=float(abs(delta).mean()), bias=float(delta.mean())
                )
    rng = np.array(
        [np.ptp([v["point"] for v in r["dual"]["arms"].values()]) for r in active]
    )
    out["variation"] = dict(
        median=float(np.median(rng)),
        p90=float(np.percentile(rng, 90)),
        overHalf=int((rng >= 0.5).sum()),
    )
    return out


def diagnostics(rows):
    out = {}
    for j, secs in enumerate((0, 0.5, 1.0, 1.5)):
        opts = []
        for r in rows:
            v = r["dual"]["first"][j] if r["valid"] else None
            if v is not None:
                opts.append((v, r["T"]))
        errors = [abs(t - z) for t, z in opts if z]
        out[str(secs)] = dict(
            accepted=len(opts),
            real=len(errors),
            controls=len(opts) - len(errors),
            mae=float(np.mean(errors)) if errors else None,
        )
    for k in ["windows", "tissue"]:
        opts = [r for r in rows if r[k]["time"] is not None]
        out[k] = dict(
            positive=sum(bool(r["T"]) for r in opts),
            control=sum(not r["T"] for r in opts),
            veto=sum(bool(r[k]["veto"]) for r in rows),
        )
    out["opticalDelays"] = dict(
        Counter(
            str(r["windows"]["delay"]) for r in rows if r["windows"]["time"] is not None
        )
    )
    return out


def criteria(d):
    g = d["groups"]
    s = d["safety"]["496"]
    rule = {}
    for k in ("478R", "489T"):
        c, b = g["total"]["496"], g["total"][k]
        common = s[k]["commonMAE"]
        rule[k] = dict(
            moreUseful=c["useful"] > b["useful"],
            moreAnswers=c["anyPositive"] > b["anyPositive"],
            commonMAE=bool(common and common[1] < common[0]),
            newFP=s[k]["new_fp"] == 0,
            newWrong=s[k]["new_wrong"] == 0,
        )
    rule["prior"] = {k: s[k]["new_fp"] == 0 for k in ("484R", "490")}
    rule["partitions"] = {
        k: g[k]["496"]["useful"] >= g[k]["478R"]["useful"]
        for k in ("banda", "fuera", *TAGS)
    }
    return dict(tests=rule, promote=all(all(v.values()) for v in rule.values()))


def make(rows):
    parts = split(rows)
    parts.update({t: [r for r in rows if r["tag"] == t] for t in TAGS})
    parts.update(
        {
            f"control{c}": [r for r in rows if r["case"] == c]
            for c in ("nula", "detenida")
        }
    )
    groups = {k: {m: compare(v, m) for m in METHODS} for k, v in parts.items() if v}
    result = dict(
        groups=groups,
        ablation={
            k: {m: compare(parts[k], m, "496") for m in OMIT}
            for k in ("banda", "total", "fuera")
        },
        safety={
            m: {ref: compare(rows, m, ref) for ref in PRIOR} for m in ("496T", "496")
        },
        diagnostics=diagnostics(rows),
        risk=risk_report(rows),
        networks=nets(rows),
        decisionReasons=dict(Counter(r["reason"] for r in rows if r["T"])),
        newReasons=dict(
            Counter(r["reason"] for r in rows if not r["478R"] and r["496"])
        ),
        changes=errors(rows, "496", "489T"),
        distinct=len({r["sha"] for r in rows}),
    )
    return result


def report(rows):
    result = {}
    for tag in (*TAGS, "conjunto"):
        sub = [r for r in rows if r["tag"] == tag or tag == "conjunto"]
        d = result[tag] = make(sub)
        for key in ("total", "banda", "fuera"):
            print(
                tag,
                key,
                [
                    (
                        k,
                        *(
                            round(s.get(t) or 0, 3)
                            for t in (
                                "anyPositive",
                                "point",
                                "mae",
                                "hit",
                                "correctLong",
                                "useful",
                                "wrong",
                                "fp",
                                "new_fp",
                                "new_wrong",
                            )
                        ),
                    )
                    for k, s in d["groups"][key].items()
                    if k not in ("484R", "486", "490")
                ],
            )
    main = result["conjunto"]
    main["criteria"] = criteria(main)
    parts = split(rows)
    main["intervals"] = {
        model: {
            ref: {
                g: intervals(parts[g], model, ref) for g in ("total", "banda", "fuera")
            }
            for ref in ("478R", "489T")
        }
        for model in ("496T", "496")
    }
    print(main["criteria"])
    (HERE / "Resultados496.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    return result
