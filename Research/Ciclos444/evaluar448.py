"""Aplica la política fijada primero. Etiquetas e identidad se usan solo al evaluar."""

import csv
import json
from collections import Counter

from datos448 import WORK, HERE
from lector448 import verify
from metricas448 import main
from politica448 import reader
from comparar448 import score


def run():
    import torch
    import banco444

    torch.set_num_threads(1)
    verify()
    banco444.verify_identity()
    rows = []
    for tag in ["examen", "replica"]:
        source = banco444.read(tag)
        observed = score("444" + tag)
        for r, s in zip(observed, source, strict=True):
            assert r["key"] == s["key"] and r["sha"] == s["sha"] and r["T"] == s["T"]
            assert isinstance(r["neighbor"], bool) and r["pair"] == s["pair"]
            pred, why = reader(r)
            r.update(
                tag=tag,
                reason=why,
                soloTiempo=reader(r, threshold=1.1, veto=0)[0],
                soloApertura=reader(r, weight=0, veto=0)[0],
            )
            r["448"] = pred
            r["442"] = r.pop("final")
            r["376"] = (
                {k: r["anterior_" + k] for k in ["t", "at", "side"]}
                if r["anterior_side"]
                else None
            )
            rows.append(r)
    assert (
        len(rows) == 384
        and len({r["seed"] for r in rows}) == 64
        and len({r["key"] for r in rows}) == 384
    )
    assert Counter(r["case"] for r in rows) == {
        "llega": 128,
        "detenida": 128,
        "nula": 128,
    }
    (HERE / "Evaluacion448.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    with (HERE / "Evaluacion448.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "key",
                "serie",
                "mano",
                "vecino",
                "caso",
                "tope",
                "T90",
                "inicio",
                "inicio_estimado",
                "T376",
                "T442",
                "T448",
                "visual446",
                "motivo448",
                "red448",
                "estado_final",
                "cambio",
            ]
        )
        for r in rows:
            show = lambda value: (
                ""
                if value is None
                else ">=8"
                if value["side"] == 1
                else round(value["t"], 5)
            )
            w.writerow(
                [
                    r["key"],
                    r["tag"],
                    r["seed"],
                    int(r["neighbor"]),
                    r["case"],
                    r["limit"],
                    r["T"],
                    r["start"],
                    r["origin"],
                    *(show(r[m]) for m in ("376", "442", "448")),
                    r["obs"]["time"] or "",
                    r["reason"],
                    r["net"]["cross"],
                    r["net"]["end"],
                    r["net"]["gain"],
                ]
            )
    verify()
    result = main(rows)
    print(result["promote"])


if __name__ == "__main__":
    run()
