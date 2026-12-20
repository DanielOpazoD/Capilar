"""Asignación fija anterior a la captura de los seis bancos."""

import json
from pathlib import Path

C = Path(__file__).resolve().parents[3] / "build" / "ciclos84"
SETS = {
    str(i): {
        group: range(
            3800001 + 1000 * i + 100 * j,
            3800001 + 1000 * i + 100 * j + (48 if i == 89 else 24),
        )
        for j, group in enumerate(("prueba", "testigo"))
    }
    for i in range(84, 90)
}


def save():
    plan = {k: {g: list(s) for g, s in groups.items()} for k, groups in SETS.items()}
    assert len(set().union(*(a for g in SETS.values() for a in g.values()))) == 336
    C.mkdir(exist_ok=True, parents=True)
    path = C / "sets.json"
    if not path.exists():
        temp = path.with_suffix(".part")
        temp.write_text(json.dumps(plan, indent=1) + "\n")
        temp.replace(path)
    assert json.loads(path.read_text()) == plan


if __name__ == "__main__":
    save()
