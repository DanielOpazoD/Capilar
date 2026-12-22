"""Generar el panel local y comprobar la muestra releída y el grupo adicional."""

import json
from metricas251 import ROOT, read, compare
from comparar251 import groups

rows = groups()[0]
replay = read(ROOT / "Relectura.json")
expected = {
    r["key"]
    for i, r in enumerate(rows)
    if i % 96 == 0
    or bool(r["244"]) != bool(r["250"])
    or (
        r["250"]
        and (
            compare(r, "250")[1]
            or compare(r, "250")[0] >= 0.5
            or compare(r, "244")[0] >= 0.5
        )
    )
}
assert expected == {v["key"] for v in replay} and len(replay) == len(expected)
assert all(0 <= v["difference"] < 0.001 for v in replay)
a = read(ROOT / "Resultado.json")
confirm = read(ROOT / "Confirmacion.json")
labels = {
    "t2": "6 a menos de 8 s · examen",
    "total": "Examen 251 completo",
    "principal": "Banco principal",
    "deriva": "Cambio de iluminación",
    "estres": "Reto lento completo",
    "base": "Reto lento · contraste base",
    "alto": "Reto lento · contraste alto",
    "t0": "Menos de 3 s",
    "t1": "De 3 a menos de 6 s",
    "t3": "8 s o más",
    "old": "Histórico anterior",
    "extra": "Confirmación · 48 manos",
    "extraBase": "Confirmación · contraste base",
    "extraAlto": "Confirmación · contraste alto",
}
sets = a["sets"]
sets.update(
    extra=confirm["sets"]["total"],
    extraBase=confirm["sets"]["base"],
    extraAlto=confirm["sets"]["alto"],
)
decision = (
    "Se cumplieron los criterios del examen principal."
    if a["passed"]
    else "El candidato no cumplió todos los criterios del examen principal."
)
d = dict(
    labels=labels,
    sets=sets,
    calibration=a["calibration"],
    color=read(ROOT / "EfectoColor.json"),
    decision=decision,
    missing=a["missing"],
    clocks=a["clocks"],
    pair=read(ROOT/"Pareja.json"),
    safe=read(ROOT/"Reloj.json"),
)
template = (ROOT / "Panel.in.html").read_text()
assert template.count("__DATA__") == 1
(ROOT / "Panel.html").write_text(
    template.replace(
        "__DATA__", json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    )
)
print(
    "Relectura",
    len(replay),
    "diferencia máxima",
    max(a["difference"] for a in replay),
    "grupos",
    len(labels),
)
