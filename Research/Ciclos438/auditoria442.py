"""Medir en tomas individuales antes de comparar pares. La auditoría no cambia decisiones."""

import json

import numpy as np

from metricas442 import HERE, compare, read, tally


def risk(y, score):
    assert y.shape == score.shape and np.isfinite(score).all()
    if not len(y):
        return None
    return {
        "n": len(y),
        "observed": float(y.mean()),
        "predicted": float(score.mean()),
        "brier": float(((score - y) ** 2).mean()),
        "constant": float(y.var()),
    }


def interventions(rows):
    table = {r["key"]: r for r in rows}
    matches = json.loads((HERE / "Pixeles442b.json").read_text())["interventions"][
        "pairs"
    ]
    assert len(matches) == 480
    output = {}
    for axis in ("light", "motion"):
        for case in ("llega", "detenida", "nula"):
            ids = [
                (table[p["a"]], table[p["b"]])
                for p in matches
                if p["axis"] == axis and p["case"] == case
            ]
            if not ids:
                continue
            assert all(a["seed"] == b["seed"] and a["T"] == b["T"] for a, b in ids)
            report = {}
            for k in ("prev436r", "final"):

                def tally_pairs(c, ids=ids):
                    return sum(int(c(a, b)) for a, b in ids)

                dt = [
                    abs(float(a[k + "_t"]) - float(b[k + "_t"]))
                    for a, b in ids
                    if a[k + "_t"] and b[k + "_t"]
                ]
                report[k] = {
                    "n": len(ids),
                    "shared": len(dt),
                    "mae_change": float(np.mean(dt)) if dt else None,
                    "changed": tally_pairs(
                        lambda a, b, k=k: a[k + "_side"] != b[k + "_side"]
                    ),
                    "lost": tally_pairs(
                        lambda a, b, k=k: (
                            a["stats"][k].get("useful")
                            and not b["stats"][k].get("useful")
                            or False
                        )
                    ),
                    "gained": tally_pairs(
                        lambda a, b, k=k: (
                            b["stats"][k].get("useful")
                            and not a["stats"][k].get("useful")
                            or False
                        )
                    ),
                    "extra_fp": tally_pairs(
                        lambda a, b, k=k: (
                            b["stats"][k].get("fp")
                            and not a["stats"][k].get("fp")
                            or False
                        )
                    ),
                }
            output[axis + "_" + case] = report
    return output


def audit(rows):
    valid = [r for r in rows if int(r["valid"])]
    t = np.array([float(r["T"] or 0) for r in valid])

    def field(k):
        return np.array([float(r[k]) for r in valid])

    crossing = {
        k: risk(t > 0, field(k))
        for k in (
            "cross438",
            "cross441",
            "cross432",
            "event430",
            "tabular_cross438",
            "temporal_cross438",
            "hipotesis_cross438",
            "pares_cross438",
        )
    }
    short = (t > 0) & (t < 8)
    a, b = field("referenceTime"), field("candidateTime")
    e0, e1 = abs(t - a), abs(t - b)
    hit0 = (e0 < 0.5) & (a > 0) & (a < 8) & short
    hit1 = (e1 < 0.5) & (b > 0) & (b < 8) & short
    outcome = {
        "priorOK": risk(hit0, field("priorOK438")),
        "altOK": risk(hit1, field("altOK438")),
        "harm": risk(
            ((hit0 & ~hit1) | (e1 > e0 + 0.1))[short], field("harm438")[short]
        ),
        "gain": risk(
            ((hit1 & ~hit0) | (e0 > e1 + 0.1))[short], field("gain438")[short]
        ),
    }
    lut = {r["key"]: r for r in valid}
    pairs = json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]
    order = {}
    for name in (
        "cross438",
        "cross441",
        "cross432",
        "event430",
        "margin438",
        "last438",
        "hipotesis_cross438",
        "pares_cross438",
    ):
        d = [
            float(lut[p["key"]][name]) - float(lut[p["control"]][name])
            for p in pairs
            if p["key"] in lut and p["control"] in lut
        ]
        q = np.asarray(d)
        order[name] = {
            "wins": int((q > 1e-6).sum()),
            "ties": int((abs(q) <= 1e-6).sum()),
            "losses": int((q < -1e-6).sum()),
        }
    changes = {}
    for k in ("sinObservador", "sinAjuste", "prev436r", "prev430"):
        changes[k] = {
            "all": compare(rows, "final", k),
            "slow": compare(
                [r for r in rows if 6 <= float(r["T"] or 0) < 8], "final", k
            ),
        }
    edges = [r for r in rows if 7.8 <= float(r["T"] or 0) <= 8.2]
    edge = {k: tally(edges, k) for k in ("prev430", "prev436r", "final")}
    conditions = {}
    for light, motion in sorted({(r["light"], r["motion"]) for r in rows}):
        part = [r for r in rows if r["light"] == light and r["motion"] == motion]
        conditions[light + "_" + motion] = {
            k: {
                "all": tally(part, k),
                "slow": tally([r for r in part if 6 <= float(r["T"] or 0) < 8], k),
            }
            for k in ("prev436r", "final")
        }
    extra = []
    for r in rows:
        if (
            r["prev436r_side"] != r["final_side"]
            or r["stats"]["final"].get("fp")
            or r["stats"]["prev436r"].get("joint", 0)
            != r["stats"]["final"].get("joint", 0)
        ):
            extra.append(
                {
                    k: r[k]
                    for k in (
                        "key",
                        "seed",
                        "crf",
                        "family",
                        "case",
                        "light",
                        "motion",
                        "T",
                        "prev436r_t",
                        "prev436r_side",
                        "final_t",
                        "final_side",
                        "decision",
                        "cross441",
                        "cross438",
                        "margin438",
                    )
                }
            )
    return {
        "crossing": crossing,
        "correction": outcome,
        "pairs": order,
        "changes": changes,
        "edge": edge,
        "conditions": conditions,
        "exceptions": extra,
        "interventions": interventions(rows),
    }


if __name__ == "__main__":
    (HERE / "Auditoria442.json").write_text(
        json.dumps(audit(read()), indent=1, allow_nan=False) + "\n"
    )
