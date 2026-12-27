"""Cambios individuales reproducibles, incluidos controles y decisiones discordantes."""

from verificar167 import OUT, read, stats, score, suffix
from math import comb
import json


def exact(a, b):
    n = a + b
    return min(1.0, 2.0 * sum(comb(n, j) for j in range(min(a, b) + 1)) / 2**n)


def contrast(rows):
    # Manos, no vídeos, para el signo de la diferencia de rendimiento.
    outcomes = {}
    false = set()
    for r in rows:
        before = score(r, r["prior160"])
        current = score(r, r["event"])
        outcomes.setdefault(r["seed"], 0)
        outcomes[r["seed"]] += int(current["hit"]) - int(before["hit"])
        if current["fp"]:
            false.add(r["seed"])
    pos = sum(v > 0 for v in outcomes.values())
    neg = sum(v < 0 for v in outcomes.values())
    return dict(
        n=len(outcomes),
        better=pos,
        worse=neg,
        tied=len(outcomes) - pos - neg,
        signP=exact(pos, neg),
        falseHands=sorted(false),
    )


def main():
    sets = {k: read(f"Lecturas{v}.json") for k, v in suffix.items()}
    sets["all"] = sum(sets.values(), [])
    changed = []
    for r in sets["all"]:
        old, now = [score(r, r[k]) for k in ("prior160", "event")]
        if (
            old["hit"] != now["hit"]
            or old["fp"]
            or now["fp"]
            or old["valid"] != now["valid"]
        ):
            changed.append(
                dict(
                    key=r["key"],
                    seed=r["seed"],
                    slot=r["slot"],
                    T=r["T"],
                    previous=r["prior160"],
                    current=r["event"],
                    reason=r["reason"],
                    validOld=old["valid"],
                    validNew=now["valid"],
                    hitOld=old["hit"],
                    hitNew=now["hit"],
                    fpOld=old["fp"],
                    fpNew=now["fp"],
                )
            )
    data = dict(hands={k: contrast(v) for k, v in sets.items()}, changes=changed)
    (OUT / "Cambios.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
