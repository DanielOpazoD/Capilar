"""Informes emparejados. Un vídeo puede estar bien localizado y mal cronometrado."""

from collections import Counter
import json
import numpy as np

from metricas448 import mark
from metricas478 import stats
from metricas484 import band, partition, bootstrap
from rutas490 import HERE

PRIOR = ("448", "454", "460", "466", "466S", "472R", "478R", "484", "484R")
ABLATIONS = {
    "sinZonas": "zones",
    "sinLuz": "lighting",
    "sinRed": "network",
    "sinAmpliar": "expand",
    "sinVeto": "veto",
    "sinAjustar": "adjust",
}
METHODS = ("460", "472R", "478R", "484", "484R", "486", "489T", "490", *ABLATIONS)
TAGS = ("examen", "replica", "extra")


def split(rows):
    result = partition(rows)
    ids = {r["seed"] for r in result["banda"]}
    result["controlBanda"] = [r for r in result["control"] if r["seed"] in ids]
    for field in ["glove", "motion", "light", "neighbor", "contrast", "family"]:
        for value in sorted({r[field] for r in result["banda"]}):
            subset = [r for r in result["banda"] if r[field] == value]
            result[field + str(value) + "Banda"] = subset
    return result


def compare(rows, key, ref="478R"):
    d = stats(rows, key, ref)
    d.update(
        hands=len({r["seed"] for r in rows}),
        emitted=d.get("emitted", 0),
        controlFP=d["nula"] + d["detenida"],
    )
    cases = [r for r in rows if r["T"]]
    d["anyPositive"] = sum(r[key] is not None for r in cases)
    d["precise"] = d["hit"] / d["point"] if d["point"] else None
    d["biasPerPoint"] = d.get("bias", 0.0) / d["point"] if d["point"] else None
    d["usefulHands"] = len({r["seed"] for r in rows if mark(r, r[key])["useful"]})
    return d


def auc(y, v):
    y = np.asarray(y, bool)
    x = np.asarray(v)
    d = x[y, None] - x[~y][None, :]
    return dict(
        n=len(y),
        auc=float(((d > 0) + 0.5 * (d == 0)).mean()) if d.size else None,
        brier=float(((x - y) ** 2).mean()) if len(x) else None,
    )


def networks(rows):
    valid = [r for r in rows if r["valid"]]
    target = [r for r in valid if band(r)]
    stops = {(r["seed"], r["crf"]): r for r in valid if r["case"] == "detenida"}
    result = {}
    for model in ("level", "delta", "paired", "warp", "clock", "boundary"):

        def value(r, side=False):
            if model in ("clock", "boundary"):
                return r[model]["late" if side else "event"]
            return r["clock"][model + ("Late" if side else "")]

        pairs = []
        for r in target:
            v = stops.get((r["seed"], r["crf"]))
            if v:
                pairs.append(value(r) - value(v))
        d = np.array(pairs)
        result[model] = dict(
            event=auc([r["T"] for r in valid], [value(r) for r in valid]),
            side=auc([r["T"] >= 8 for r in target], [value(r, True) for r in target]),
            pairs=len(pairs),
            ordered=int((d > 1e-6).sum()),
            reversed=int((d < -1e-6).sum()),
            ties=int((np.abs(d) <= 1e-6).sum()),
        )
    return result


def intervals(rows, model, ref):
    return bootstrap([dict(r, **{"478R": r[ref]}) for r in rows], model)


def diagnostics(rows):
    result = []
    for r in rows:
        p, q = mark(r, r["478R"]), mark(r, r["490"])
        if not (
            q["fp"]
            or p["fp"]
            or p["wrong"] != q["wrong"]
            or p["useful"] != q["useful"]
            or p["emitted"] != q["emitted"]
        ):
            continue
        result.append(
            {
                k: r[k]
                for k in (
                    "tag",
                    "seed",
                    "key",
                    "case",
                    "T",
                    "crf",
                    "limit",
                    "glove",
                    "neighbor",
                    "motion",
                    "light",
                    "contrast",
                    "478R",
                    "486",
                    "490",
                    "reason",
                )
            }
        )
    return result


def gates(groups, safety, tags):
    base = groups["banda"]["478R"]
    corrected = groups["banda"]["486"]
    cand = groups["banda"]["490"]
    fixed = dict(
        improved=base["mae"] is not None
        and corrected["mae"] is not None
        and corrected["mae"] < base["mae"],
        moreHits=corrected["hit"] > base["hit"],
        unchanged=not any(
            corrected["new_" + k] or corrected["lost_" + k]
            for k in ("fp", "wrong", "point", "long")
        ),
    )
    tests = dict(
        precision=base["mae"] is not None
        and cand["mae"] is not None
        and cand["mae"] < base["mae"],
        useful=cand["useful"] > base["useful"],
        coverage=cand["emitted"] >= base["emitted"],
        points=cand["point"] >= base["point"],
        hits=cand["hit"] >= base["hit"],
        prolonged=cand["correctLong"] >= base["correctLong"],
        otherTimes=groups["fuera"]["490"]["useful"]
        >= groups["fuera"]["478R"]["useful"],
        replication=all(
            groups[t + "Banda"]["490"]["useful"]
            >= groups[t + "Banda"]["478R"]["useful"]
            for t in tags
        ),
    )
    incident = {
        k: not (v["new_fp"] or v["new_wrong"]) for k, v in safety["490"].items()
    }
    return dict(
        fixed=fixed,
        complete=tests,
        safety=incident,
        promote=all(tests.values()) and all(incident.values()),
    )


def compute(rows):
    parts = split(rows)
    groups = {k: {m: compare(v, m) for m in METHODS} for k, v in parts.items()}
    safety = {
        m: {k: compare(rows, m, k) for k in PRIOR} for m in ("486", "489T", "490")
    }
    tags = sorted({r["tag"] for r in rows})
    return dict(
        groups=groups,
        safety=safety,
        criteria=gates(groups, safety, tags),
        networks=networks(rows),
        intervals={
            m: {k: intervals(parts[k], m, "478R") for k in ("total", "banda")}
            for m in ("486", "489T", "490")
        },
        distinct=len({r["sha"] for r in rows}),
        differences=diagnostics(rows),
        reasons=dict(Counter(r["reason"] for r in parts["banda"])),
    )


def report(rows):
    data = {}
    for tag in (*TAGS, "conjunto"):
        sub = [r for r in rows if r["tag"] == tag or tag == "conjunto"]
        data[tag] = d = compute(sub)
        for part in ("banda", "total"):
            print(
                tag,
                part,
                [
                    (
                        m,
                        *[
                            round(d["groups"][part][m].get(k) or 0, 3)
                            for k in (
                                "emitted",
                                "point",
                                "mae",
                                "hit",
                                "correctLong",
                                "fp",
                                "wrong",
                                "useful",
                                "new_fp",
                                "new_wrong",
                            )
                        ],
                    )
                    for m in ("478R", "484R", "486", "489T", "490")
                ],
            )
    d = data["conjunto"]
    print("Criterios", d["criteria"])
    (HERE / "Resultados490.json").write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    return data


if __name__ == "__main__":
    report(
        list(map(json.loads, (HERE / "Evaluacion490.jsonl").read_text().splitlines()))
    )
