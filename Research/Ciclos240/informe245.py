"""Panel independiente de red. Solo usa resultados reproducibles de los motores ya evaluados."""

from comparar245 import sets
from metricas245 import ROOT, read, compare
import json

main, groups, history = sets()
sample = read(ROOT / "Relectura.json")
expect = {
    r["key"]
    for i, r in enumerate(main)
    if i % 120 == 0
    or any(bool(r[k]) != bool(r["244"]) for k in ("232", "238", "acuerdo"))
    or (r["244"] and (compare(r, "244")[1] or compare(r, "244")[0] >= 0.5))
}
assert len(sample) == len(expect) == 40 and expect == {r["key"] for r in sample}
assert all(0 <= r["difference"] < 0.001 for r in sample)
out = read(ROOT / "Resultado.json")
assert out["passed"] and not any(any(x.values()) for x in out["new"].values())
assert (
    out["sets"]["total"]["244"]["valid"] == 213
    and out["sets"]["total"]["244"]["hit"] == 196
)
assert all(k["244"] is None for k in read(ROOT / "Fiabilidad245.json")["same"])
labels = {
    "total": "Examen 245 completo",
    "principal": "Banco principal",
    "deriva": "Cambio de iluminación",
    "estres": "Reto lento completo",
    "base": "Reto lento · contraste base",
    "alto": "Reto lento · contraste alto",
    "t0": "Menos de 3 segundos",
    "t1": "De 3 a menos de 6 segundos",
    "t2": "De 6 a menos de 8 segundos",
    "t3": "8 segundos o más",
    "old": "Histórico anterior",
    "all": "Histórico y examen",
}
data = dict(
    labels=labels,
    sets={k: out["sets"][k] for k in labels},
    optical=read(ROOT / "Optica245.json"),
    reasons=out["missing"],
)
f = (ROOT / "Panel.in.html").read_text()
assert f.count("__DATA__") == 1
(ROOT / "Panel.html").write_text(
    f.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
)
print("Panel de 245 y muestra de 40 videos verificados")
