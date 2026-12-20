"""Examen único. La inferencia no recibe los objetivos del simulador."""

from bancos120 import *
from sello124 import check
from inferir122 import process
from aprender123 import meta
from lector123 import predict_stage
from verificar125 import OUT, measure, dictamen, methods, suffix
import csv, sys


def evaluate(k):
    check()
    dest = folder(k)
    save(k)
    process(k)
    rr = read(dest / "rows.json")
    v = [r for r in rr if r["idx"] is not None]
    u, p = load_np(dest / "122.npz"), load_np(dest / "prev.npz")
    policy = read(ROOT / "r124/Politica.json")
    events, why, z, g = predict_stage(*meta(v), p, u, policy)
    bank = names[k]
    tag = suffix[bank]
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
                "117",
                "124",
                "anuncio_relativo",
                "motivo",
                "consenso",
                "dispersion",
            ]
        )
        for r in rr:
            r["base"] = r["anchor"]
            i = r["idx"]
            r["event"] = events[i] if i is not None else r["origin"]
            r["reason"] = why[i] if i is not None else "sin perfil"
            diag = {} if i is None else {j: float(a[i]) for j, a in {**z, **g}.items()}
            r["diagnostic"] = diag
            w.writerow(
                [
                    r["seed"],
                    r["key"],
                    r["slot"],
                    r["glove"],
                    r["camera"],
                    r["T"],
                    *[r[m]["t90"] if r[m] else None for m in methods],
                    r["event"]["at"] - r["start"] if r["event"] else None,
                    r["reason"],
                    diag.get("consensus"),
                    diag.get("spread"),
                ]
            )
    write(OUT / f"Lecturas{tag}.json", rr)
    report = measure(rr, bank)
    write(OUT / f"Medidas{tag}.json", report)
    print(k, report["all"]["event"], report["slow"]["event"], report["new"], flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        if k == "final":
            write(OUT / "Dictamen.json", dictamen())
            print(dictamen())
        else:
            assert k in NEW
            evaluate(k)
