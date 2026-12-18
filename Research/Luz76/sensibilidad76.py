"""Cómo cambian los aciertos y falsos al retirar controles. No elige una regla en el examen."""

from collections import Counter

from capas66 import save
from evaluar61 import score, stats

from bancos76 import HERE, NEW  # isort: skip
from archivo76 import DEV, PAST
from evaluar76 import evaluate
from politica76 import gates, verify


def study(rows):
    keys = ["voto", "sin espacio", "sin luz", "sin tiempo", "completo"]
    variants = {k: [] for k in keys}
    single = Counter()
    for r in rows:
        if r["before"] or not r["z"]:
            continue
        q, x, d, j, z, s = (r[k] for k in ("q", "x", "d", "judge", "z", "route"))
        reasons = gates(q, x, d, j, z, s)
        point = dict(t90=s["t"], at=q["start"] + 9.90)
        v = score(r, point)
        if r["T"] and len(reasons) == 1:
            single[reasons[0]] += 1
        if z["vote"] >= 2.0:
            variants["voto"].append((r, v))
        for key, why in [
            ("sin espacio", "gradientes incompatibles"),
            ("sin luz", "luz alternativa plausible"),
            ("sin tiempo", "tiempo incierto"),
            ("completo", None),
        ]:
            if all(c == why for c in reasons):
                variants[key].append((r, v))
        assert bool(r["new"]) == bool(not reasons)
    return dict(
        rows=len(rows),
        rules={k: stats(z) for k, z in variants.items()},
        sole=dict(single),
    )


def main():
    verify()
    result = {}
    for name, groups in [("desarrollo", DEV), ("anteriores", PAST), ("nuevas", NEW)]:
        result[name] = study([r for g in groups for r in evaluate(g)])
    save(HERE / "Sensibilidad.json", result)


if __name__ == "__main__":
    main()
