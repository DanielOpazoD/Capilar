"""Informe autocontenido para examinar los resultados sin conexión."""

from metricas257 import ROOT, read
import json


def render():
    data = read(ROOT / "Resultado.json")
    audit = read(ROOT / "Auditoria.json")
    del audit["changes"]
    pair = read(ROOT / "Ejemplo250.json")
    examples = {v["key"]: v for v in read(ROOT / "lecturas" / "215.json")}
    for v in pair:
        r = examples[v["key"]]
        v.update(candidate=r["256"], why=r["via"], detail=r["scores"])
    groups = read(ROOT / "Trasplante255.json")
    data.update(
        current=read(ROOT / "Ejemplo257.json"),
        audit=audit,
        pair=pair,
        stress=groups,
        dev=read(ROOT / "Gemelos253.json"),
    )
    payload = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("</", "<\\/")
    template = (ROOT / "panel.in").read_text()
    assert template.count("@DATOS@") == 1
    (ROOT / "Panel.html").write_text(template.replace("@DATOS@", payload))


if __name__ == "__main__":
    render()
