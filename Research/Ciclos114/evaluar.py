"""Auditoría de todos los vídeos, incluidos los que no tienen perfil."""

import sys, csv
import torch
from datos114 import ROOT, read, write, data, TEST
from motor114 import interpret
from cierre import check
from verificar import suffix, measure, dictamen

OUT = ROOT / "r119"


def evaluate(bank):
    check()
    tag = suffix[bank]
    rr, a, sat = data(bank, True)
    ev, why, diag, signals = interpret(a, sat)
    curves = {}
    for r in rr:
        i = r["idx"]
        r["base"] = r["anchor"]
        for k, events in ev.items():
            r[k] = events[i] if i is not None else r["origin"]
        r["reason"] = why[i] if i is not None else "sin perfil"
        r["diagnostic"] = diag[i] if i is not None else None
        if i is not None:
            curves[r["key"]] = {
                str(n): signals[n]["curve"][i].round(5).astype(float).round(5).tolist()
                for n in (110, 111, 116)
            }
    write(OUT / f"Lecturas{tag}.json", rr)
    write(OUT / f"Curvas{tag}.json", curves)
    with (OUT / f"Lecturas{tag}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "mano",
                "toma",
                "variante",
                "guante",
                "camara",
                "T90_simulado",
                "82B",
                "85",
                "110",
                "114",
                "115",
                "116",
                "117",
                "anuncio_relativo",
                "motivo",
                "alerta_color",
                "riesgo_compartido",
            ]
        )
        for r in rr:
            m = r["diagnostic"] or {}
            w.writerow(
                [
                    r["seed"],
                    r["key"],
                    r["slot"],
                    r["glove"],
                    r["camera"],
                    r["T"],
                    *[
                        (r[j] or {}).get("t90")
                        for j in (
                            "origin",
                            "base",
                            "graph",
                            "v114",
                            "v115",
                            "v116",
                            "event",
                        )
                    ],
                    r["event"]["at"] - r["start"] if r["event"] else None,
                    r["reason"],
                    m.get("alert"),
                    m.get("shared"),
                ]
            )
    result = measure(rr, bank)
    write(OUT / f"Medidas{tag}.json", result)
    print(bank, result["all"]["event"], result["new"], flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        if k == "final":
            write(OUT / "Dictamen.json", dictamen())
            print(dictamen())
        else:
            assert k in TEST
            evaluate(k)
