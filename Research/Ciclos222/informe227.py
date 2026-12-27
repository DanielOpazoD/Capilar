"""Construcción del panel local y auditoría de falsos positivos por toma."""

import json
from comparar227 import ROOT, group, series, KEYS, compare

rows, history, full = series()
z = group("Resultado")
for r in full:
    if r["226"]:
        assert r["226"]["at"] - r["226"]["onset"] <= 10
panels = dict(nuevo=rows, **history)
control = {}
for name, g in panels.items():
    bad = {k: {r["key"] for r in g if compare(r, k)[1]} for k in KEYS}
    control[name] = dict(
        common=sorted(set.intersection(*bad.values())),
        new214=sorted(bad["226"] - bad["214"]),
        new220=sorted(bad["226"] - bad["220"]),
        all={k: sorted(v) for k, v in bad.items()},
    )
for k in KEYS:
    assert sum(len(v["all"][k]) for v in control.values()) == z["sets"]["all"][k]["fp"]
payload = {k: z[k] for k in ("sets", "bayes", "promote")}
payload["extension"] = group("Confirmacion")
html = (
    (ROOT / "Panel.in.html")
    .read_text()
    .replace("@@DATA@@", json.dumps(payload, ensure_ascii=False, allow_nan=False))
)
for name, data in [
    ("Panel.html", html),
    ("Controles.json", json.dumps(control, indent=1) + "\n"),
]:
    file = ROOT / name
    if not file.exists():
        file.write_text(data)
    assert file.read_text() == data
print("FP nuevos frente a 220", sum(len(r["new220"]) for r in control.values()))
