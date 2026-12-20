"""Examen único. La inferencia no recibe los objetivos del simulador."""

from bancos132 import *
from sello136 import check
from inferir134 import infer as infer134, load as nets134
from rasgos133 import features, add134
from puerta135 import calculate, emit, message
from verificar137 import OUT, measure, dictamen, methods, suffix
import csv, sys


def evaluate(k):
    check()
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    rr, a, sat = films(k)
    _, baseline, p, _ = earlier(a, sat)
    u = infer122(nets122(), a.x)
    w = infer128(nets128(), a.x)
    full = infer134(nets134(), a.x)
    np.savez(dest / "134.npz", **full)
    d, old, ref = features(a.origin, a.anchor, baseline, a.start, p, u, w, a.x)
    test = calculate(d, read(ROOT / "r133/Politica.json"))
    control = emit(a.start, test)
    d.update(add134(full))
    z = calculate(d, read(ROOT / "r135/Politica.json"))
    events = emit(a.start, z)
    why = [message(e) for e in events]

    def describe(i):
        return dict(
            weights=z["weights"][i].tolist(),
            dates=z["dates"][i].tolist(),
            proposal=float(z["when"][i]),
            opened=bool(z["opened"][i]),
            margin=float(z["margin"][i]),
            consensus=float(d["vote"][i]),
            old=old[i],
            no134=control[i],
            no134Date=float(test["when"][i]),
        )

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
                "130",
                "136",
                "anuncio_relativo",
                "motivo",
                "consenso",
                "margen_de_apertura",
            ]
        )
        for r in rr:
            r["base"] = r["anchor"]
            i = r["idx"]
            r["prev"] = ref[i] if i is not None else r["origin"]
            r["event"] = events[i] if i is not None else r["origin"]
            r["reason"] = why[i] if i is not None else "sin perfil"
            diag = {} if i is None else describe(i)
            r["diagnostic"] = diag
            r["secondary"] = dict(potential=diag["proposal"]) if i is not None else None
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
                    diag.get("margin"),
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
