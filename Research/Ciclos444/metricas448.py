"""La unidad de remuestreo es la mano. Los dos brazos siempre viajan juntos."""

from collections import Counter, defaultdict
from pathlib import Path
import json

import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = (
    "376",
    "442",
    "448",
    "soloTiempo",
    "soloApertura",
    "temporal",
    "sinObservador",
)


def mark(r, out):
    t = r["T"]
    a = Counter(
        eligible=int(bool(t) and t < 8),
        positive=int(bool(t)),
        control=int(not t),
        prolonged=int(bool(t) and t >= 8),
    )
    if out is None:
        a["abstain"] = 1
        return a
    a["emitted"] = 1
    if not t or out["at"] + 1e-7 < r["start"] + t:
        a["fp"] = 1
        a["early" if t else r["case"]] = 1
        return a
    if out["side"] == 1:
        a["correctLong" if t >= 8 else "wrong"] = 1
        a["useful"] = int(t >= 8)
        return a
    assert out["side"] == -1 and 0 < out["t"] < 8
    if t >= 8:
        a["wrong"] = 1
        return a
    a["point"] = 1
    a["error"] = abs(out["t"] - t)
    a["bias"] = out["t"] - t
    a["hit"] = a["useful"] = int(a["error"] < 0.5 - 1e-9)
    return a


def summary(rows, method):
    s = Counter()
    common = []
    for r in rows:
        a = mark(r, r[method])
        b = mark(r, r["442"])
        s.update(a)
        for k in ("fp", "wrong", "hit", "point", "useful"):
            s["new_" + k] += int(a[k] > b[k])
            s["lost_" + k] += int(a[k] < b[k])
        if a["point"] and b["point"]:
            common.append((b["error"], a["error"]))
    for k in [
        "eligible",
        "point",
        "hit",
        "correctLong",
        "wrong",
        "fp",
        "control",
        "detenida",
        "nula",
        "early",
        "abstain",
        "useful",
    ]:
        s.setdefault(k, 0)
    return dict(
        s,
        files=len(rows),
        mae=s["error"] / s["point"] if s["point"] else None,
        coverage=s["point"] / s["eligible"] if s["eligible"] else None,
        common=len(common),
        commonMAE=np.mean(common, 0).tolist() if common else None,
    )


def bootstrap(rows):
    units = defaultdict(lambda: np.zeros(6))
    for r in rows:
        a, b = (mark(r, r[k]) for k in ("442", "448"))
        units[r["seed"]] += np.array(
            [b[k] - a[k] for k in ("point", "hit", "useful", "fp")]
            + [
                (b["error"] - a["error"]) if b["point"] and a["point"] else 0,
                int(b["point"] and a["point"]),
            ]
        )
    rng = np.random.default_rng(448)
    values = 0
    for group in ("examen", "replica"):
        seeds = sorted({r["seed"] for r in rows if r["tag"] == group})
        if seeds:
            mat = np.stack([units[s] for s in seeds])
            values = values + mat[rng.integers(len(mat), size=(10000, len(mat)))].sum(1)
    result = dict(
        zip(
            ("point", "hit", "useful", "fp"),
            np.percentile(values[:, :4], [2.5, 97.5], axis=0).T.tolist(),
        )
    )
    co = values[values[:, 5] > 0]
    result["commonMAE"] = (
        np.percentile(co[:, 4] / co[:, 5], [2.5, 97.5]).tolist() if len(co) else None
    )
    return result


def net_scores(rows):
    result = {}
    valid = [r for r in rows if r["valid"]]
    for name in ("direct", "single", "multi", "paired", "cross"):
        a = np.array([r["net"][name] for r in valid])
        b = np.array([bool(r["T"]) for r in valid])
        dif = a[b, None] - a[~b][None, :]
        result[name] = dict(
            n=len(a),
            auc=float(np.mean((dif > 0) + 0.5 * (dif == 0))),
            brier=float(np.mean((a - b) ** 2)),
            mae=float(
                np.mean(
                    [
                        abs(
                            r["net"][name + "Time" if name != "cross" else "time"]
                            - r["T"]
                        )
                        for r in valid
                        if r["T"]
                    ]
                )
            ),
        )
    return result


def main(rows):
    groups = {
        "total": rows,
        "principal": [r for r in rows if not r["neighbor"]],
        "vecino": [r for r in rows if r["neighbor"]],
        "lentos": [r for r in rows if 6 <= (r["T"] or 0) < 8],
    }
    for tag in ("examen", "replica"):
        groups[tag] = [r for r in rows if r["tag"] == tag]
    for i in range(4):
        groups["banda" + str(i)] = [r for r in rows if r["band"] == i and r["T"]]
    for c in (18, 28):
        groups["crf" + str(c)] = [r for r in rows if r["crf"] == c]
    report = {g: {m: summary(rr, m) for m in METHODS} for g, rr in groups.items()}
    report["networks"] = net_scores(rows)
    report["intervals"] = {
        k: bootstrap(groups[k]) for k in ["total", "principal", "vecino", "lentos"]
    }
    pairs = defaultdict(dict)
    for r in rows:
        pairs[r["pair"]][r["neighbor"]] = r
    assert len(pairs) == 192 and all(len(pair) == 2 for pair in pairs.values())
    report["neighbor"] = {}
    for k in ("442", "448"):
        flags = Counter()
        for pair in pairs.values():
            a, b = [mark(pair[v], pair[v][k]) for v in (False, True)]
            for field in ("fp", "hit", "point", "useful", "wrong"):
                flags["gain_" + field] += int(b[field] > a[field])
                flags["loss_" + field] += int(a[field] > b[field])
        report["neighbor"][k] = dict(flags)

    def win(group):
        a, b = report[group]["442"], report[group]["448"]
        return (
            b["point"] > a["point"]
            and b["hit"] > a["hit"]
            and b["mae"] < a["mae"]
            and not (b["new_fp"] or b["new_wrong"])
        )

    report["promote"] = win("total") and win("principal")
    (HERE / "Resultados448.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    return report


if __name__ == "__main__":
    main(
        [json.loads(s) for s in (HERE / "Evaluacion448.jsonl").read_text().splitlines()]
    )
