"""Contabilidad pareada. Ningún control antiguo puede compensar otro falso nuevo."""

import csv
import sys
from collections import Counter, defaultdict

import numpy as np
from capas66 import save
from evaluar61 import score, stats

from banco74 import HERE, HOME
from base74 import DEV, NEW, PAST
from comparar74 import cohort

VERSIONS = ("73B", "73R", "74")


def classify(r):
    from politica74 import decide

    b = r["base"]
    q = r["q"]
    x = r["x"]
    evt, why = decide(b, q, x, r["review73"])
    assert not b or (evt and b["onset"] == evt["onset"] and b["at"] == evt["at"])
    if evt:
        assert 0 < evt["t90"] <= 10
    old = score(r, b)
    revised = score(r, dict(b, t90=r["review73"]) if b else None)
    result = score(r, evt)
    assert old["valid"] == revised["valid"] and old["fp"] == revised["fp"]
    return {**r, "73B": old, "73R": revised, "74": result, "why": why, "event": evt}


def summary(rows):
    a = {k: stats([(r, r[k]) for r in rows]) for k in VERSIONS}
    a["added"] = stats([(r, r["74"]) for r in rows if not r["base"]])
    a["same"] = stats([(r, r["74"]) for r in rows if r["base"]])
    a["newFP"] = [r["key"] for r in rows if r["74"]["fp"] and not r["73B"]["fp"]]
    a["oldFP"] = [r["key"] for r in rows if r["73B"]["fp"]]
    a["recovered"] = sum(r["74"]["hit"] and not r["73R"]["hit"] for r in rows)
    a["lost"] = sum(not r["74"]["hit"] and r["73R"]["hit"] for r in rows)
    return a


def paired(rows):
    hands = defaultdict(lambda: np.zeros(8))
    for r in rows:
        if not r["T"]:
            continue
        b = r["73R"]
        e = r["74"]
        h = hands[r["group"], r["seed"]]
        h += [
            1,
            b["valid"],
            e["valid"],
            b["hit"],
            e["hit"],
            b["error"] or 0,
            e["error"] or 0,
            (e["error"] or 0) * b["valid"],
        ]
    a = np.stack(list(hands.values()))
    rng = np.random.default_rng(7409)
    draws = np.concatenate(
        [a[rng.integers(len(a), size=(250, len(a)))].sum(1) for _ in range(40)]
    )
    n, p, q, x, y, old, new, common = draws.T

    def ci(x):
        return np.nanquantile(x, [0.025, 0.975]).tolist()

    with np.errstate(invalid="ignore", divide="ignore"):
        return dict(
            hands=len(a),
            coverage_pp=ci(100 * (q - p) / n),
            yield_pp=ci(100 * (y - x) / n),
            mae=ci(new / q - old / p),
            mae_same=ci((common - old) / p),
            accuracy_pp=ci(100 * (y / q - x / p)),
        )


def evaluate(rows):
    events = [r for r in rows if r["name"] != "reto"]
    challenge = [r for r in rows if r["name"] == "reto"]
    cross = [r for r in events if r["T"] is not None]
    orig = [r for r in events if r["73B"]["valid"]]
    keys = [(r["group"], r["name"], r["key"]) for r in rows]
    assert len(keys) == len(set(keys))
    detail = dict(
        under3=[r for r in cross if r["T"] < 3],
        from3=[r for r in cross if 3 <= r["T"] < 5.5],
        from55=[r for r in cross if 5.5 <= r["T"] < 6],
        under6=[r for r in cross if r["T"] < 6],
        from6=[r for r in cross if 6 <= r["T"] < 7.5],
        from75=[r for r in cross if r["T"] >= 7.5],
        slow=[r for r in cross if r["T"] >= 6],
        fastClock=[r for r in orig if r["base"]["t90"] < 5.5],
        trueFast=[r for r in orig if r["base"]["t90"] < 5.5 and r["T"] < 5.5],
        wrongFast=[r for r in orig if r["base"]["t90"] < 5.5 <= r["T"]],
        weak=[
            r for r in cross if r["q"] and (r["q"]["initial"] < 3 or r["q"]["snr"] < 4)
        ],
        ineligible73=[r for r in cross if not r["entered73"]],
        gloves=[r for r in events if r["glove"]],
        bare=[r for r in events if not r["glove"]],
        bounce=[r for r in cross if r["mode"] == "rebote"],
        other=[r for r in cross if r["mode"] != "rebote"],
    )
    return dict(
        main=summary(events),
        stress=summary(challenge),
        detail={k: summary(v) for k, v in detail.items()},
        intervals=paired(events),
        seen=sum(bool(r["x"]) for r in cross),
        entered73=sum(r["entered73"] for r in cross),
        reasons=dict(Counter(r["why"] for r in cross if not r["base"])),
        stressTypes={
            mode: summary([r for r in challenge if r["mode"] == mode])
            for mode in sorted(set(r["mode"] for r in challenge))
        },
    )


def export(r):
    a = {
        k: r[k]
        for k in (
            "group",
            "name",
            "key",
            "seed",
            "case",
            "mode",
            "law",
            "glove",
            "T",
            "start",
            "entered73",
        )
    }
    a.update(seen=bool(r["x"]), why=r["why"])
    for k in VERSIONS:
        a.update({k + "_" + field: v for field, v in r[k].items()})
    if r["event"]:
        a.update({k: r["event"].get(k) for k in ("onset", "at", "reviewAt")})
    for k in ("snr", "initial", "legacy", "quality"):
        a[k] = (r["q"] or {}).get(k)
    for k in (
        "t",
        "span",
        "evidence",
        "stress",
        "shift",
        "remaining",
        "crossing",
        "rb",
        "green",
        "rgb",
        "error",
    ):
        a[k] = (r["x"] or {}).get(k)
    return a


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for row in rows for k in row)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(rows)


def main(final):
    from politica74 import check

    check()
    groups = (*DEV, *PAST, "historico", *NEW) if final else sys.argv[1:]
    results = {}
    cases = []

    def show(g, rows):
        v = evaluate(rows)
        results[g] = v
        u = v["main"]
        print(
            g,
            *[
                (k, u[k]["valid"], u[k]["hit"], round(u[k]["mae"] or 0, 3), u[k]["fp"])
                for k in VERSIONS
            ],
            "nuevos",
            len(u["newFP"]),
            len(v["stress"]["newFP"]),
            flush=True,
        )

    for g in groups:
        rows = [classify(r) for r in cohort((g,))]
        show(g, rows)
        cases.extend(rows)
    if final:
        for name, group in (("nuevas", NEW), ("anteriores", PAST), ("desarrollo", DEV)):
            show(name, [r for r in cases if r["group"] in group])
        truth = results["nuevas"]["main"]
        assert (
            truth["74"]["crossings"] == 960
            and truth["74"]["controls"] == 1920
            and results["nuevas"]["stress"]["74"]["controls"] == 1536
        )
        assert all(
            len({r["group"] for r in cases if r["seed"] == s}) == 1
            for s in {r["seed"] for r in cases if r["group"] in NEW}
        )
        clean = all(
            not row[k]["newFP"] for row in results.values() for k in ("main", "stress")
        )
        results["passed"] = clean and all(
            truth["74"]["valid"] > truth[k]["valid"]
            and truth["74"]["hit"] > truth[k]["hit"]
            and truth["74"]["mae"] <= truth[k]["mae"]
            for k in VERSIONS[:2]
        )
    dest = HERE if final else HOME
    save(dest / "Resultados.json", results)
    write(dest / "Comparacion.csv", [export(r) for r in cases])


if __name__ == "__main__":
    main("--final" in sys.argv)
