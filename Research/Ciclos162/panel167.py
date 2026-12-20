"""Laboratorio sin red. Los perfiles del gráfico son mediciones del atlas."""

import json
from sello166 import ROOT


def load(name):
    return json.loads((ROOT / name).read_text())


def panel():
    metrics = {
        k: load(f"r167/Medidas{v}.json")["all"]
        for k, v in {"Principal": "", "Luz": "Deriva", "Lentos": "Estres"}.items()
    }
    entries = load("r162/Codec.json")
    traces = load("r162/Trazas.json")
    result = load("r162/Pares.json")

    def index(name):
        return {r["key"]: r for r in load(name)}

    c = index("r167/LecturasEstres.json")
    r = index("r162/Lecturasrgb0.json")

    def reading(row):
        return dict(
            y=row["event"]["t90"] if row["event"] else None,
            registered=row["idx"] is not None,
            reason=row["reason"].replace(
                "La recuperación no alcanza el 90 % en las tres ventanas",
                "El lector no confirmó el 90 % en tres ventanas",
            ),
        )

    def test(k):
        return dict(rgb0=reading(r[k]), crf27=reading(c[k]), signals=traces.get(k, {}))

    cases = []
    for entry in entries:
        a, b = entry["keys"]
        pos = r[a]
        cases.append(
            dict(
                seed=pos["seed"],
                t=pos["T"],
                slot=pos["slot"] // 2,
                data=[test(a), test(b)],
            )
        )
    assert len(cases) == 96
    report = load("r167/Etapas.json")
    data = dict(
        metrics={"Total": load("r167/Errores.json")["total"], **metrics},
        cases=cases,
        twin=load("reto/ParesRGB.json"),
        readings=load("r166/Gemelos.json"),
        comparison=result,
        passed=report["passed"],
        stages=[report["banks"][k] for k in ("all", "167", "deriva", "estres")],
        incident=load("r167/Incidente.json")[0],
        provenance=load("r167/Herencia.json"),
        stability=load("r167/Estabilidad.json"),
        regression=load("r166/Regresion.json"),
    )
    v = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("</", "<\\/")
    (ROOT / "Panel.html").write_text(
        (ROOT / "plantilla.html").read_text().replace("__LAB__", v)
    )


if __name__ == "__main__":
    panel()
