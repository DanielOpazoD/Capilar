"""Informe local de las pruebas sobre las mismas manos."""

from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "Verificacion478.json").read_text())
sets = []
for title, part in [
    ("Confirmación · 24 manos", "extra"),
    ("Examen y réplica · 48 manos", "retrospectiva"),
]:
    for label, key in [
        ("Todas", "total"),
        ("RGB conservado", "crf0"),
        ("Compresión moderada", "crf18"),
        ("Compresión fuerte", "crf28"),
        ("Con guante", "gloveTrue"),
        ("Cambio en otro dedo", "neighborTrue"),
        ("Guante y vecino", "guanteVecino"),
        ("Con movimiento adicional", "motion1"),
    ]:
        if key not in d[part]:
            continue
        group = d[part][key]
        sets.append(
            dict(
                title=title + " · " + label,
                independent=part == "extra",
                rows=[
                    dict(
                        name=m,
                        **{
                            k: group[m].get(k, 0)
                            for k in [
                                "eligible",
                                "control",
                                "prolonged",
                                "claims",
                                "correctLong",
                                "wrong",
                                "fp",
                                "point",
                                "hit",
                                "mae",
                                "files",
                            ]
                        },
                    )
                    for m in ("460", "466S", "472R", "478", "478R")
                ],
            )
        )
(HERE / "Capilar478.html").write_text(
    (HERE / "panel478.template")
    .read_text()
    .replace("__DATA__", json.dumps(sets, ensure_ascii=False))
)
