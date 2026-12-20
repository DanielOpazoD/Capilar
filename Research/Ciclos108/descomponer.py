"""Separar corrección, admisiones y causas de abstención tras la decisión."""

from pathlib import Path
import json
from verificar import score, read

ROOT = Path(__file__).resolve().parent


def examine(rows):
    result = {}
    for band in ("all", "slow"):
        rr = [r for r in rows if band == "all" or (r["T"] or 0) >= 6]
        enhanced = []
        for r in rr:
            old = score(r, r["base"])
            new = score(r, r["event"])
            category = (
                "same"
                if r["base"] == r["event"]
                else "addition"
                if not r["base"]
                else "revised"
                if r["event"]
                else "removed"
            )
            enhanced.append((r, old, new, category))
        outcomes = {}
        for cat in ("same", "addition", "revised", "removed"):
            part = [(r, b, e) for r, b, e, c in enhanced if c == cat]
            pair = [(b, e) for r, b, e in part if b["valid"] and e["valid"]]
            outcomes[cat] = dict(
                count=len(part),
                hands=len({r["seed"] for r, b, e in part}),
                valid=sum(e["valid"] for r, b, e in part),
                gains=sum(e["hit"] and not b["hit"] for r, b, e in part),
                losses=sum(b["hit"] and not e["hit"] for r, b, e in part),
                newFP=sum(e["fp"] and not b["fp"] for r, b, e in part),
                earlier=sum(e["t"] < b["t"] for b, e in pair),
                improved=sum(e["error"] < b["error"] for b, e in pair),
                maeChange=sum(e["error"] - b["error"] for b, e in pair) / len(pair)
                if pair
                else None,
            )
        missed = [
            r for r, b, e, c in enhanced if r["T"] is not None and not e["emitted"]
        ]
        false = [
            dict(
                key=r["key"],
                slot=r["slot"],
                time=e["t"],
                early=e["early"],
                prior=b["fp"],
            )
            for r, b, e, c in enhanced
            if e["fp"]
        ]
        result[band] = dict(
            outcomes=outcomes,
            abstentions=len(missed),
            missingProfile=sum(r["idx"] is None for r in missed),
            false=false,
        )
    return result


if __name__ == "__main__":
    result = {}
    for k in (109, 110, 111, 113):
        result[k] = examine(read(ROOT / f"r{k}/Lecturas.json"))
    (ROOT / "r113/Componentes.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )
