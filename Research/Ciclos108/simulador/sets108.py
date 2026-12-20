"""Asignación fija anterior a la captura de los cuatro bancos."""

import json
from pathlib import Path

C = Path(__file__).resolve().parents[3] / "build" / "ciclos108"
SETS = {
    str(i): {
        group: range(
            4900001 + 1000 * (i - 109) + 100 * j,
            4900001 + 1000 * (i - 109) + 100 * j + (48 if i == 113 else 24),
        )
        for j, group in enumerate(("prueba", "testigo"))
    }
    for i in (109, 110, 111, 113)
}


def save():
    plan = {k: {g: list(s) for g, s in groups.items()} for k, groups in SETS.items()}
    assert len(set().union(*(a for g in SETS.values() for a in g.values()))) == 240
    C.mkdir(exist_ok=True, parents=True)
    path = C / "sets.json"
    if not path.exists():
        temp = path.with_suffix(".part")
        temp.write_text(json.dumps(plan, indent=1) + "\n")
        temp.replace(path)
    assert json.loads(path.read_text()) == plan


if __name__ == "__main__":
    save()
