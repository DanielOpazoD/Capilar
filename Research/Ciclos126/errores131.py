"""Tras la decisión, identificar qué falló en los lentos y en los controles limítrofes."""

from verificar131 import OUT, read, suffix, stats, score, methods, ROOT
import json
from collections import Counter


def diagnose(bank, tag):
    base = ROOT.parents[1] / "build/ciclos126" / bank
    rows = read(f"Lecturas{tag}.json")
    metadata = {}
    for arm in sorted(set(r["arm"] for r in rows)):
        for h in set(r["seed"] for r in rows if r["arm"] == arm):
            for entry in json.loads((base / arm / f"{h}.json").read_text()):
                metadata[entry["key"]] = entry
    slow = [r for r in rows if r["T"] and 6 <= r["T"] < 8]
    stops = [r for r in rows if not r["T"] and metadata[r["key"]]["case"] == "parada"]

    def gap(r):
        return 100 * (metadata[r["key"]]["ceiling"] - 0.1)

    def reason(r):
        s = score(r, r["event"])
        if s["hit"]:
            return "acierto"
        if s["valid"]:
            return "error >= 1 s" if s["error"] >= 1 else "error entre 0,5 y 1 s"
        if s["fp"]:
            return "prematuro"
        return r["reason"]

    table = {}
    for a, b in [(0, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 101)]:
        group = [r for r in stops if a <= gap(r) < b]
        table[f"{a}-{b}"] = dict(
            n=len(group), fp={m: stats(group, m)["fp"] for m in methods}
        )
    problems = []
    for r in rows:
        s = score(r, r["event"])
        if s["fp"] or (s["valid"] and s["error"] >= 1):
            v = metadata[r["key"]]
            problems.append(
                dict(
                    hand=r["seed"],
                    slot=r["slot"],
                    truth=r["T"],
                    mode=v["mode"],
                    kind=v["case"],
                    floor=v["ceiling"],
                    estimates={m: score(r, r[m])["t"] for m in methods},
                    reason=r["reason"],
                    diagnostic=r["diagnostic"],
                )
            )
    return dict(
        slow=dict(n=len(slow), breakdown=Counter(map(reason, slow))),
        stopGroups=table,
        problems=problems,
    )


if __name__ == "__main__":
    out = {k: diagnose(k, v) for k, v in suffix.items()}
    (OUT / "Errores.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )
