"""Reproducir la clasificación del 275 y comparar las cuatro condiciones en cada mano."""

import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

from etapas275 import CUTS, STAGES, key, read, study
from prefijos import get, write

HERE = Path(__file__).resolve().parent


def track_states(group):
    """Contar una vez cada mano aunque sus cuatro parejas diverjan simultáneamente."""
    counts = {}
    for cut in CUTS:
        visible = Counter()
        persistent = Counter()
        clean_only = absent_clean = missing = 0
        for four in group:
            states = [r["at"][cut] for r in four]
            assert all(v in STAGES for v in states)
            visible[sum(v not in STAGES[:3] for v in states)] += 1
            if "unavailable" in states:
                missing += 1
                continue
            n = states.count("persistent")
            persistent[n] += 1
            clean_only += int(n == 1 and states[0] == "persistent")
            absent_clean += int(n > 0 and states[0] != "persistent")
        assert sum(visible.values()) == len(group)
        assert sum(persistent.values()) + missing == len(group)
        counts[str(cut)] = {
            "differentPixelsIn0to4Arms": [visible[i] for i in range(5)],
            "unavailable": missing,
            "persistentIn0to4Arms": [persistent[i] for i in range(5)],
            "onlyCleanPersistent": clean_only,
            "onlyPerturbedPersistent": absent_clean,
        }
    return {"hands": len(group), "at": counts}


def by_hand(pairs):
    grouped = defaultdict(list)
    for row in pairs:
        if row["group"] == "estres":
            grouped[row["seed"]].append(row)
    hands = []
    for records in grouped.values():
        four = sorted(records, key=lambda r: r["slot"])
        assert [r["slot"] for r in four] == [0, 2, 4, 6]
        assert len({(r["t90"], r["maxOnGrid"]) for r in four}) == 1
        assert 6 <= four[0]["t90"] < 8
        hands.append(four)
    return {
        "all": track_states(hands),
        "actual89to90": track_states([h for h in hands if h[0]["maxOnGrid"] >= 0.89]),
    }


def main(folder, source="Gemelos287.csv"):
    table = folder / "Compresion.csv"
    replay = read(table) if table.is_file() else []
    expected = get(folder / "Divergencias.json")
    summary = {}
    by_condition = {}
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(
        [
            "bank",
            "group",
            "seed",
            "slot",
            "t90",
            "maxOnGrid",
            *[f"after{int(1000 * t)}ms" for t in CUTS],
        ]
    )
    for bank, name, n in [
        ("primary", source, 96),
        ("confirmation", "GemelosConfirmacion.csv", 48),
    ]:
        subset = [r for r in replay if r["bank"] == bank]
        linked = {key(r): r for r in subset}
        assert len(linked) == len(subset)
        rows, summary[bank] = study(read(folder / name), linked, expected[bank])
        for r in rows:
            writer.writerow(
                [bank, *key(r), r["t90"], r["maxOnGrid"], *[r["at"][d] for d in CUTS]]
            )
        by_condition[bank] = by_hand(rows)
        assert by_condition[bank]["all"]["hands"] == n
    path = folder / "Etapas.csv"
    if path.exists():
        assert text.getvalue() == path.read_text()
    else:
        path.write_text(text.getvalue())
    write(folder / "Etapas.json", summary)
    write(folder / "PorMano.json", by_condition)


if __name__ == "__main__":
    assert __debug__
    main(HERE)
