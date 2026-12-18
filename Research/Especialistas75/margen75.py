"""Cuántos aciertos y falsos se habrían añadido al retirar barreras. Solo diagnóstico."""

from capas66 import save
from evaluar61 import score, stats

from bancos75 import HERE, NEW  # isort: skip
from base74 import DEV

from calibrar75 import corrected
from evaluar75 import evaluate
from politica75 import calibration, common, verify
from referencia75 import PRIOR


def count(rows):
    samples = {k: [] for k in ("voto", "comun", "sensibilidad", "completo")}
    for r in rows:
        if r["event"] or not r["d"]:
            continue
        q, x, d = r["q"], r["x"], r["d"]
        t = corrected(x, d, calibration()) if d["t"] < 5.5 else d["t"]
        if not 0.5 <= t <= 9.90:
            continue
        k = score(r, dict(t90=t, at=q["start"] + 9.90))
        if d["vote"] >= 2.65:
            samples["voto"].append((r, k))
        if common(q, x, d):
            continue
        samples["comun"].append((r, k))
        if (
            min(a["vote"] for a in d["trials"]) < 1.5
            or max(a["upper"] for a in d["trials"]) >= 0.065
            or max(abs(a["t"] - d["t"]) for a in d["trials"])
            > (0.35 if d["t"] < 3.5 else 0.65)
        ):
            continue
        samples["sensibilidad"].append((r, k))
        if r["new"]:
            samples["completo"].append((r, k))

    def compact(v):
        m = stats(v)
        return {k: m[k] for k in ("valid", "hit", "fp", "mae")}

    return {k: compact(v) for k, v in samples.items()}


if __name__ == "__main__":
    verify()
    out = {}
    for k, groups in (("desarrollo", DEV), ("historicas", PRIOR), ("nuevas", NEW)):
        rows = sum([evaluate(g) for g in groups], [])
        out[k] = count(rows)
    save(HERE / "Margen.json", out)
