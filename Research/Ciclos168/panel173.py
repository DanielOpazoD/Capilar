"""Laboratorio interactivo autónomo, reconstruible desde los resultados."""

import json
from verificar173 import ROOT, read, suffix
from pares168 import load


def panel():
    def index(rr):
        return {r["key"]: r for r in rr}

    def small(r):
        return dict(
            estimate=r["event"]["t90"] if r["event"] else None,
            old=r["prior166"]["t90"] if r["prior166"] else None,
            reason=r["reason"],
            gate=r["diagnostic"].get("clocks"),
        )

    a = index(read("LecturasEstres.json"))
    b = index(load("Lecturasrgb0.json"))
    traces = load("Trazas.json")
    cases = []
    for c in sorted(load("Codec.json"), key=lambda q: q["seed"]):
        x, y = c["keys"]
        assert a[x]["T"] and a[y]["T"] is None
        cases.append(
            dict(
                hand=c["seed"],
                scenario=c["slot"] // 2,
                truth=a[x]["T"],
                split=c["variants"]["original"]["first"],
                rows=[
                    dict(mov=small(a[k]), rgb=small(b[k]), trace=traces[k])
                    for k in (x, y)
                ],
            )
        )
    assert len(cases) == 96
    decision = read("Etapas.json")
    reg = load("Regresion.json")
    metrics = [read("Errores.json")["total"]] + [
        read(f"Medidas{v}.json")["all"] for v in suffix.values()
    ]
    entry = dict(
        metrics=metrics,
        results=decision,
        pairs=load("Pares.json"),
        cases=cases,
        prior=reg["twins"][0],
        drift=reg["drift"],
        curve=load("Trayectoria.json"),
        changes=read("Cambios.json")["hands"],
    )
    text = json.dumps(
        entry, allow_nan=False, separators=(",", ":"), ensure_ascii=False
    ).replace("</", "<\\/")
    (ROOT / "Panel.html").write_text(
        (ROOT / "plantilla.html").read_text().replace("__INFO__", text)
    )


if __name__ == "__main__":
    panel()
