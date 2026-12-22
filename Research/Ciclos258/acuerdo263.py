"""Anexo exploratorio sin dependencia de etiquetas para combinar las decisiones."""

from comparar263 import groups
from metricas263 import report, matched, strata, ROOT, read, compare
import json


def intersect(first, second):
    if not first or not second:
        return None
    if abs(first["at"] - second["at"]) > 1e-6:
        raise ValueError("Decisiones en instantes distintos")
    return second


def check(rows):
    for r in rows:
        for model, base in (("common", "244"), ("both", "256")):
            r[model] = intersect(r[base], r["262"])
            if compare(r, model)[1]:
                assert compare(r, base)[1] and compare(r, "262")[1]

    def result(r):
        out = {s: report(r, s) for s in ["244", "256", "262", "common", "both"]}
        for key in ["common", "both"]:
            out[key]["new"] = sorted(set(out[key]["false"]) - set(out["244"]["false"]))
            out[key]["matched"] = matched(r, "244", key)
        return out

    return dict(
        all=result(rows),
        slow=result(strata(rows)["t2"]),
        fast=result(strata(rows)["t0"]),
    )


def run():
    m, c, h, _ = groups()
    out = {
        key: check(rows)
        for key, rows in [
            ("trial", m),
            ("confirm", c),
            ("archive", h),
            ("combined", m + c),
        ]
    }
    for k, v in out.items():
        for sub in ["all", "slow"]:
            print(
                k,
                sub,
                [
                    (s, x["valid"], x["hit"], round(x["mae"], 5), x["fp"], x["large"])
                    for s, x in v[sub].items()
                ],
            )
    p = ROOT / "Acuerdo.json"
    if not p.exists():
        p.write_text(json.dumps(out, allow_nan=False, indent=1) + "\n")
    assert read(p) == out


if __name__ == "__main__":
    run()
