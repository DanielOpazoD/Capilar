"""Congelar una propuesta por tanda. Nunca ajustar con los resultados de esa tanda."""

import sys
import csv
import json
from importlib import import_module
import numpy as np
import torch
from datos import read, write, sha
from motor108 import (
    ROOT,
    CACHE,
    folder,
    install,
    inference,
    loadnets,
    dataset,
    development,
    run,
    stamp,
    verify,
)


def champion(stop):
    last = 85
    for k in range(109, min(stop, 112)):
        r = read(folder(k) / "Pares.json")
        assert read(folder(k) / "Politica.json")["previous"] == last
        if r["pass"]:
            last = k
    return last


def develop(k):
    root = folder(k)
    if (root / "Sello.json").exists():
        raise FileExistsError("Ronda ya cerrada")
    prev = champion(k)
    install(k)
    rows, a = development()
    rr = [r for r in rows if r["idx"] is not None]
    before, _ = run(prev, a)
    split = np.array([r["seed"] for r in rr])
    module = import_module(f"r{k}.regla")
    tt = np.array([r["T"] or -1 for r in rr])
    shifts = np.array([r["start"] - r["onset"] for r in rr])
    predictions = inference(module, loadnets(k), a)
    p, report = module.learn(a, before, predictions, tt, shifts, split)
    p.update(previous=prev)
    write(root / "Desarrollo.json", report)
    write(root / "Politica.json", p)
    print(json.dumps(p), flush=True)
    print(json.dumps(report, ensure_ascii=False)[:1500], flush=True)


def seal(k):
    dest = folder(k) / "Sello.json"
    if dest.exists():
        raise FileExistsError("Sello existente")
    write(dest, stamp(k))
    verify(k)


def table(rr, dest):
    with dest.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "mano",
                "brazo",
                "camara",
                "guante",
                "variante",
                "T90_real",
                "82B",
                "85",
                "previo",
                "nuevo",
                "decision",
            ]
        )
        for r in rr:
            w.writerow(
                [
                    r["seed"],
                    r["arm"],
                    r["camera"],
                    r["glove"],
                    r["slot"],
                    r["T"],
                    *(
                        (r[j] or {}).get("t90")
                        for j in ["origin", "anchor", "base", "event"]
                    ),
                    r["reason"],
                ]
            )


def evaluate(k):
    import subprocess

    root = folder(k)
    root.mkdir(exist_ok=True)
    previous = champion(k)
    if k < 113:
        verify(k)
        assert previous == read(root / "Politica.json")["previous"]
        current = k
    else:
        closure = read(root / "Cierre.json")
        assert closure["champion"] == previous and closure["results"] == [
            sha(folder(j) / "Pares.json") for j in range(109, 112)
        ]
        current = previous
        previous = 85
    rr, a = dataset(k)
    base, _ = run(previous, a)
    candidate, why = run(current, a)
    for r in rr:
        i = r["idx"]
        if i is None:
            r.update(base=r["origin"], event=r["origin"], reason="sin perfil")
        else:
            r.update(base=base[i], event=candidate[i], reason=why[i])
    write(root / "Lecturas.json", rr)
    table(rr, root / "Comparacion.csv")
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "auditoria/medir.py"),
            str(root / "Lecturas.json"),
            str(root / "Pares.json"),
        ],
        check=True,
    )
    d = read(root / "Pares.json")
    print(
        "ciclo",
        k,
        "base",
        previous,
        "candidato",
        current,
        "adopción",
        d["pass"],
        d["gate"]["failed"],
    )
    for g in ["all", "slow"]:
        for m in ["origin", "anchor", "base", "event"]:
            a = d["global"][g][m]
            print(g, m, *[a[j] for j in ["crossings", "valid", "hit", "mae", "fp"]])
    print("falsos nuevos", d["newFPs"], d["newFPsAnchor"])


if __name__ == "__main__":
    torch.set_num_threads(1)
    k = int(sys.argv[1])
    for arg in sys.argv[2:]:
        if arg == "develop":
            develop(k)
        elif arg == "seal":
            seal(k)
        elif arg == "evaluate":
            evaluate(k)
        elif arg == "final" and k == 113:
            folder(113).mkdir(exist_ok=True)
            write(
                folder(113) / "Cierre.json",
                dict(
                    champion=champion(113),
                    results=[sha(folder(j) / "Pares.json") for j in range(109, 112)],
                ),
            )
        else:
            raise ValueError(arg)
