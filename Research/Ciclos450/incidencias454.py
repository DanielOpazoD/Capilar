"""Separar cambios de fuente, decisiones y colisiones de archivos idénticos."""

from collections import defaultdict, Counter
import json
from datos452 import HERE
from metricas448 import mark


def audit(rows):
    files = defaultdict(list)
    for r in rows:
        files[r["sha"]].append(r)
    collisions = []
    for sha, rs in files.items():
        if len(rs) == 1:
            continue
        assert len(rs) == 2 and {r["case"] for r in rs} == {"llega", "detenida"}
        assert len({r["seed"] for r in rs}) == 1
        y, n = sorted(rs, key=lambda r: r["T"] is None)
        collisions.append(
            dict(
                sha=sha,
                seed=y["seed"],
                goal=y["T"],
                stop=n["limit"],
                level=y["crf"],
                decision=y["454"],
            )
        )
    events = []
    for r in rows:
        a, b = [mark(r, r[k]) for k in ("448", "454")]
        if not (
            a["fp"]
            or b["fp"]
            or a["wrong"]
            or b["wrong"]
            or a["point"] != b["point"]
            or a["hit"] != b["hit"]
        ):
            continue
        events.append(
            {
                k: r[k]
                for k in [
                    "key",
                    "seed",
                    "case",
                    "T",
                    "limit",
                    "crf",
                    "tag",
                    "pair",
                    "448",
                    "454",
                    "reason",
                ]
            }
            | dict(before=a, after=b)
        )
    return dict(
        collisions=collisions,
        changesOrErrors=events,
        reasons={
            str(c): Counter(
                r["reason"] for r in rows if r["crf"] == c and 6 <= (r["T"] or 0) < 8
            )
            for c in [0, 18, 28]
        },
    )


if __name__ == "__main__":
    result = audit(
        [json.loads(s) for s in (HERE / "Evaluacion454.jsonl").read_text().splitlines()]
    )
    (HERE / "Incidencias454.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(result["reasons"])
