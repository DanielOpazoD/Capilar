"""Contrastes diagnósticos por mano. No calibran lectores ni cambian sus decisiones."""

import json

import numpy as np

from evaluar346 import ROOT, average, read, score, summary


def areas(records):
    # Cada mano tiene una recuperación verdadera y una detención.
    x = np.array([[float(a["net_score"]), float(b["net_score"])] for a, b in records])
    d = x[:, 0] - x[:, 1]
    order = x[:, 0, None] - x[None, :, 1]
    return {
        "n": len(d),
        "above": int((d > 0).sum()),
        "tied": int((d == 0).sum()),
        "auc": float(((order > 0) + 0.5 * (order == 0)).mean()),
        "margin": float(np.median(d)),
    }


def main():
    rr = read("Examen346.csv")
    samples = json.loads((ROOT / "Curvas346.json").read_text())
    policy = json.loads((ROOT / "Politica346.json").read_text())["corrected"]
    by = {}
    for r in rr:
        k = (r["seed"], r["case"], r["light"] == "base")
        assert k not in by and (r["key"] in samples) == (r["valid"] == "True")
        by[k] = r
        r["stats"] = {
            m: score(r, m)
            for m in ("base", "fecha", "estricto", "amplio", "libre", "trampa")
        }
    assert len(by) == 500
    ids = sorted({r["seed"] for r in rr})
    outcome = {}
    for fixed, name in [(False, "luz"), (True, "base")]:
        paired = [(by[h, "llega", fixed], by[h, "detenida", fixed]) for h in ids]
        complete = [(a, b) for a, b in paired if a["net_score"] and b["net_score"]]
        d = {"pairs": areas(complete)}
        d["byLimit"] = {}
        for v in sorted({b["limit"] for a, b in complete}):
            group = [(a, b) for a, b in complete if b["limit"] == v]
            d["byLimit"][v] = areas(group) | {
                "false": {
                    m: sum(bool(b["stats"][m].get("false")) for a, b in group)
                    for m in ("base", "estricto", "amplio", "libre")
                }
            }
        d["byTime"] = [
            areas([(a, b) for a, b in complete if int(a["band"]) == k])
            for k in range(5)
        ]
        d["loss"] = {}
        for target, rows in [
            ("recover", [a for a, b in paired]),
            ("stop", [b for a, b in paired]),
        ]:
            ok = [r for r in rows if r["valid"] == "True"]
            supported = [
                r
                for r in ok
                if float(r["estimated_support"]) >= 0.5
                and float(r["estimated_conflict"]) < 4
            ]
            d["loss"][target] = {
                "registered": len(ok),
                "supported": len(supported),
                "aboveVeto": sum(
                    float(r["net_score"]) >= policy["soft"] for r in supported
                ),
                "aboveHigh": sum(
                    float(r["net_score"]) >= policy["strong"] for r in supported
                ),
                "prior": sum(bool(r["base_t"]) for r in rows),
                "strict": sum(bool(r["estricto_t"]) for r in rows),
            }
        outcome[name] = d
    null = [
        samples[r["key"]] for r in rr if r["case"] == "nula" and r["key"] in samples
    ]
    outcome["null"] = {
        k: float(np.abs([v[k] for v in null]).mean()) for k in ["visible", "residual"]
    }
    ac = [(by[h, "llega", False], by[h, "llega", True]) for h in ids]
    outcome["drift"] = {
        k: average(abs(float(a[k]) - float(b[k])) for a, b in ac if a[k] and b[k])
        for k in ["clockRaw", "net_t", "estimated_start"]
    }
    fixed = [r for r in rr if r["light"] == "base"]
    outcome["trapVsStrict"] = {
        k: sum(
            bool(r["stats"]["trampa"].get(k)) and not r["stats"]["estricto"].get(k)
            for r in fixed
        )
        for k in ("joint", "false")
    }
    outcome["trapVsStrict"]["n"] = len(fixed)
    # Diferenciar el instante mínimo para disponer de las ventanas del instante histórico
    # usado solo para penalizar anticipaciones, incluso si la revisión llegó después.
    for r in rr:
        if r["estricto_t"]:
            assert float(r["estricto_at"]) == float(r["base_at"])
    outcome["retrospective"] = sum(
        bool(r["estricto_t"])
        and float(r["estricto_at"]) < float(r["estimated_start"]) + 9.875 - 1e-6
        for r in rr
    )
    outcome["byCodec"] = {
        c: {
            m: summary([r for r in rr if r["crf"] == c and r["light"] != "base"], m)
            for m in ("base", "fecha", "estricto", "amplio")
        }
        for c in sorted({r["crf"] for r in rr})
    }
    (ROOT / "Contrastes346.json").write_text(
        json.dumps(outcome, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return outcome


if __name__ == "__main__":
    main()
