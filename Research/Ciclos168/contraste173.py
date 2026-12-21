"""Efectos pareados por mano completa. Incluye abstenciones y controles."""

from verificar173 import read, suffix, OUT, score, stats, methods
from collections import Counter, defaultdict
from random import Random
import json


def by_hand(rows):
    # Suficientes por mano. Al remuestrear se conservan todas sus condiciones.
    group = defaultdict(list)
    for r in rows:
        group[r["seed"]].append(r)

    def counts(rr, m):
        x = [score(r, r[m]) for r in rr]
        return [
            sum(a["valid"] for a in x),
            sum(a["hit"] for a in x),
            sum(a["error"] or 0 for a in x),
        ]

    return [
        [len(rr)]
        + sum(
            (
                counts(rr, k)
                for k in [
                    "base",
                    "last",
                    "reference",
                    "prior148",
                    "prior154",
                    "prior160",
                    "prior166",
                    "event",
                ]
            ),
            [],
        )
        for rr in group.values()
    ]


def bootstrap(rows):
    a = by_hand(rows)
    if not a:
        return {}
    rng = Random(78173)
    keys = ["coverage", "yield", "precision", "mae"]
    out = {
        k: {q: [] for q in keys}
        for k in (
            "base",
            "last",
            "reference",
            "prior148",
            "prior154",
            "prior160",
            "prior166",
        )
    }
    for _ in range(10000):
        r = [sum(vals) for vals in zip(*rng.choices(a, k=len(a)))]
        n = r[0]
        for j, k in enumerate(out):
            m = 1 + 3 * j
            old, hit, err = r[m : m + 3]
            new, ok, e = r[-3:]
            out[k]["coverage"].append((new - old) / n)
            out[k]["yield"].append((ok - hit) / n)
            if old and new:
                out[k]["precision"].append(ok / new - hit / old)
                out[k]["mae"].append(e / new - err / old)

    def ci(v):
        v.sort()
        return [v[int(0.025 * len(v))], v[int(0.975 * len(v))], len(v)] if v else None

    return {k: {q: ci(v) for q, v in m.items()} for k, m in out.items()}


def changes(rows, method):
    groups = defaultdict(list)
    for r in rows:
        a, b = score(r, r[method]), score(r, r["event"])
        if a["valid"] or b["valid"]:
            groups[
                "kept"
                if a["valid"] and b["valid"]
                else "lost"
                if a["valid"]
                else "added"
            ].append(r)
    return {
        k: dict(
            n=len(rr),
            prior=stats(rr, method),
            now=stats(rr, "event"),
            reasons=dict(Counter(r["reason"] for r in rr)),
        )
        for k, rr in groups.items()
    }


def summary(rr):
    valid = [r for r in rr if score(r, r["event"])["valid"]]
    clocks = {}
    if valid:
        for name in ("base", "previous", "selected", "posterior"):
            e = [abs(r["diagnostic"]["clocks"][name] - r["T"]) for r in valid]
            clocks[name] = dict(
                n=len(e),
                mae=sum(e) / len(e),
                hit=sum(d < 0.5 for d in e),
                large=sum(d >= 1 for d in e),
            )
    return dict(
        metrics={m: stats(rr, m) for m in methods},
        clocks=clocks,
        reasons=dict(Counter(r["reason"] for r in rr)),
        changes={
            m: changes(rr, m)
            for m in (
                "base",
                "last",
                "reference",
                "prior148",
                "prior154",
                "prior160",
                "prior166",
            )
        },
        interval=bootstrap([r for r in rr if r["T"] is not None]),
    )


def main():
    out = {}
    for bank, tag in suffix.items():
        rr = read("Lecturas" + tag + ".json")
        out[bank] = {
            k: summary(rows)
            for k, rows in dict(
                all=rr,
                middle=[r for r in rr if 6 <= (r["T"] or 0) < 8],
                tail=[r for r in rr if (r["T"] or 0) >= 8],
            ).items()
        }
        out[bank]["losses"] = [
            dict(
                seed=r["seed"],
                slot=r["slot"],
                t=r["T"],
                observed=r["event"]["t90"],
                reason=r["reason"],
                false=score(r, r["event"])["fp"],
            )
            for r in rr
            if r["event"]
            and (
                not r["T"]
                or abs(r["event"]["t90"] - r["T"]) >= 1
                or score(r, r["event"])["fp"]
            )
        ]
    (OUT / "Contraste.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
