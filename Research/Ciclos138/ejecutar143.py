"""Primero el veredicto óptico. Después, relojes de referencia y análisis de fechas."""

import csv, sys
import numpy as np
import torch
from bancos138 import (
    ROOT,
    CACHE,
    NEW,
    folder,
    names,
    read,
    write,
    legacy,
    summarize,
    films,
)
from verificar143 import OUT, measure, dictamen, methods, suffix
from inferir134 import infer as infer134, load as nets134
from lector142 import screen, finish, reason
from confirmar139 import sustained
from inferir140 import infer
from campo138 import profiles
from sello142 import check


def evaluate(k):
    check()
    name = names[k]
    tag = suffix[name]
    policy = read(ROOT / "r141/Politica.json")
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    rows, x, *_ = profiles(name)
    x = x.copy()
    x[:, :, :172] = 0
    accept, margin, f = screen(x, policy)
    persistent = sustained(f)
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
    rr, a, sat = films(k)
    np.testing.assert_array_equal(x[:, :, 172:], a.x[:, :, 172:])
    v = infer134(nets134(), a.x)
    np.savez(dest / "134.npz", q=v["q"], rgb=v["rgb"])
    old, prior, last = summarize(legacy(a, sat), v, a.x)
    events, clocks = finish(accept, a.start, old, z, policy)
    # Comparación pareada sin volver a entrenar ni cambiar una sola admisión.
    for label, component in [
        ("onlyNet", "neural"),
        ("onlyExp", "exp"),
        ("equal", "mean"),
    ]:
        raw = 0.5 * (z["neural"] + z["exp"]) if component == "mean" else z[component]
        changed = dict(z, hybrid=raw)
        altered, _ = finish(accept, a.start, old, changed, policy)
        for log, other in zip(clocks, altered, strict=True):
            if log is not None:
                log[label] = other["t90"]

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
            r["event"] = events[i] if i is not None else None
            assert r["key"] == m["key"] and bool(r["event"]) == m["confirmed"]
            r["reason"] = reason(f, i, margin) if i is not None else "Sin seguimiento"
            r["diagnostic"] = (
                dict(
                    clocks=clocks[i],
                    persistent=bool(persistent[i]),
                    margin=float(margin[i]),
                    terminal=float(f["terminal"][i]),
                    split=float(f["split"][i]),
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
