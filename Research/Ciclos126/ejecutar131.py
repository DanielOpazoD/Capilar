"""Examen único. La inferencia no recibe los objetivos del simulador."""

from bancos126 import *
from sello130 import check
from inferir128 import infer as infer128, load as nets128
from motor129 import run
from factorial130 import variants

from lector123 import predict_stage
from verificar131 import OUT, measure, dictamen, methods, suffix
import csv, sys


def evaluate(k):
    check()
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    rr, a, sat = films(k)
    _, baseline, p, _ = earlier(a, sat)
    u = infer122(nets122(), a.x)
    ref, _, oldZ, _ = predict_stage(
        a.origin, a.anchor, baseline, a.start, p, u, old_policy()
    )
    deep = infer128(nets128(), a.x)
    np.savez(dest / "128.npz", **deep)
    policy = read(ROOT / "r130/Politica.json")
    events, why, z, g = run(a.origin, a.anchor, a.start, p, u, deep, policy)
    arms = variants(a, p, u, deep, ref, oldZ["when"], events, z, policy)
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
                "124",
                "130",
                "anuncio_relativo",
                "motivo",
                "consenso",
                "dispersion",
            ]
        )
        for r in rr:
            r["base"] = r["anchor"]
            i = r["idx"]
            r["prev"] = ref[i] if i is not None else r["origin"]
            r["event"] = events[i] if i is not None else r["origin"]
            r["reason"] = why[i] if i is not None else "sin perfil"
            diag = {} if i is None else {j: float(a[i]) for j, a in {**z, **g}.items()}
            r["diagnostic"] = diag
            r["secondary"] = arms[i] if i is not None else None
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
                    diag.get("disagreement"),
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
