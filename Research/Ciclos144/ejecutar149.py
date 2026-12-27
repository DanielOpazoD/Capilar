"""Primero el veredicto óptico. Después, relojes de referencia y análisis de fechas."""

import csv, sys
import numpy as np
import torch
from bancos144 import (
    ROOT,
    NEW,
    folder,
    names,
    read,
    write,
    legacy,
    summarize,
    films,
)
from verificar149 import OUT, measure, dictamen, methods, suffix
from inferir134 import infer as infer134, load as nets134
from lector148 import screen, finish, reason
from lector142 import finish as finish142
from bancos144 import policy142
from inferir146 import infer as infer146

from inferir140 import infer
from campo144 import profiles
from sello148 import check


def evaluate(k):
    check()
    if (OUT / ("Lecturas" + suffix[names[k]] + ".json")).exists():
        raise FileExistsError("Examen ya abierto")
    name = names[k]
    tag = suffix[name]
    policy = read(ROOT / "r147/Politica.json")
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    rows, x, *_ = profiles(name)
    x = x.copy()
    x[:, :, :172] = 0
    accept, margin, f, optics = screen(x, policy)
    persistent = f["persistent"]
    # Dejar la decisión original en disco antes de calcular relojes.
    masked = [
        dict(
            key=r["key"],
            confirmed=bool(accept[r["idx"]]) if r["idx"] is not None else False,
        )
        for r in rows
    ]
    write(OUT / f"Confirmacion{tag}.json", masked)
    # Se conservan proyecciones para evaluar también controles y rechazos.
    z = infer(x, True, False)
    np.savez(dest / "140.npz", **z)
    zones = infer146(x, True, False)
    np.savez(dest / "146.npz", **zones)
    rr, a, sat = films(k)
    np.testing.assert_array_equal(x[:, :, 172:], a.x[:, :, 172:])
    v = infer134(nets134(), a.x)
    np.savez(dest / "134.npz", q=v["q"], rgb=v["rgb"])
    old, prior, last = summarize(legacy(a, sat), v, a.x)
    reference, _ = finish142(f["earlier"], a.start, old, z, policy142())
    events, clocks = finish(accept, a.start, old, z, zones, optics, policy["clock"])

    with (OUT / f"Lecturas{tag}.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "mano",
                "toma",
                "variante",
                "guante",
                "camara",
                "T90_simulado",
                "82B",
                "85",
                "130",
                "136",
                "142",
                "148",
                "anuncio_relativo",
                "motivo",
                "margen",
            ]
        )
        for r, m in zip(rr, masked, strict=True):
            i = r["idx"]
            r["base"] = r["anchor"]
            r["prev"] = prior[i] if i is not None else r["origin"]
            r["last"] = last[i] if i is not None else r["origin"]
            r["reference"] = reference[i] if i is not None else None
            r["event"] = events[i] if i is not None else None
            assert r["key"] == m["key"] and bool(r["event"]) == m["confirmed"]
            r["reason"] = reason(f, i, margin) if i is not None else "Sin seguimiento"
            r["diagnostic"] = (
                dict(
                    clocks=clocks[i],
                    persistent=bool(persistent[i]),
                    margin=float(margin[i]),
                    terminal=float(f["terminal"][i]),
                    uncertainty=float(f["uncertainty"][i]),
                    margin142=float(f["margin142"][i]),
                    score=float(f["score"][i]),
                )
                if i is not None
                else {}
            )
            writer.writerow(
                [
                    r["seed"],
                    r["key"],
                    r["slot"],
                    r["glove"],
                    r["camera"],
                    r["T"],
                    *[r[j]["t90"] if r[j] else None for j in methods],
                    r["event"]["at"] - r["start"] if r["event"] else None,
                    r["reason"],
                    r["diagnostic"].get("margin"),
                ]
            )
    write(OUT / f"Lecturas{tag}.json", rr)
    result = measure(rr, name)
    write(OUT / f"Medidas{tag}.json", result)
    print(
        k, result["all"]["event"], result["middle"]["event"], result["new"], flush=True
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        if k == "final":
            write(OUT / "Dictamen.json", dictamen())
            print(dictamen())
        else:
            assert k in NEW
            evaluate(k)
