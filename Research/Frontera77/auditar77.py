"""Distinguish the earliest detectable filter from downstream abstention."""

import json
from collections import Counter
from modelo77 import TEST
from rasgos77 import HERE, records


def audit(data):
    causes = Counter()
    combos = Counter()
    for r in data:
        if not r["T"]:
            continue
        if r["z"]:
            causes["perfil"] += 1
            continue
        q = r["q"]
        if not q:
            causes["sin señal previa"] += 1
            continue
        tests = [
            ("interrupción", q["interrupted"]),
            ("soporte", q["support"] < 10),
            ("regiones", q["regions"] < 8),
            ("caída", q["drop"] < 0.2),
            ("saturación", q["clip"] > 0.22),
            ("inestabilidad", q["stable"] > 2.75),
            ("visibilidad", q["quality"] < 0.65),
            ("inicio", q["initial"] < 2),
            ("contraste", q["legacy"] < -1),
        ]
        bad = [k for k, v in tests if v]
        causes["filtro previo" if bad else "otro"] += 1
        combos.update(bad)
    return dict(stage=dict(causes), overlap=dict(combos))


if __name__ == "__main__":
    cases = [r for g in TEST for r in records(g)]
    result = {
        "all": audit(cases),
        "slow": audit([r for r in cases if (r["T"] or 0) >= 8]),
    }
    (HERE / "Acceso.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
