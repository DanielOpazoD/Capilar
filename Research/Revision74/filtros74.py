"""Ablación posterior. Suprimir una condición a la vez sin seleccionar ni desplegar un umbral."""

from confirma74 import GROUP  # isort: skip
import numpy as np
import torch
from capas66 import save
from evaluar61 import score
from preparar73 import BANKS

from banco74 import HERE
from base74 import DEV, NEW, PAST, path
from comparar74 import records
from inferir74 import load
from politica74 import decide
from politica_b74 import robust, verify
from sensibilidad74 import analyze


def simulate(g, name):
    for r in records(g, name):
        if r["base"] or not r["x"]:
            continue
        q = r["q"]
        event, why = decide(None, q, r["x"], None)
        if event:
            continue
        # Modificar una entrada solo para el predicado de aceptación. No altera los sensores, la hora ni el reloj de salida.
        if why == "evidencia previa":
            test = dict(q, legacy=2.90)
        elif why == "relojes previos":
            test = dict(q, t=r["x"]["t"], old=r["x"]["t"])
        else:
            continue
        proposed = decide(None, test, r["x"], None)[0]
        if proposed:
            yield (r, why, proposed)


def analyze_all():
    verify()
    torch.set_num_threads(2)
    networks = load()
    out = []
    for g in (*DEV, *PAST, "historico", *NEW, GROUP):
        for name in BANKS[g][1]:
            trials = list(simulate(g, name))
            if not trials:
                continue
            with np.load(path(g, name).with_suffix(".npz"), allow_pickle=False) as f:
                d = dict(zip(f["keys"], f["x"], strict=True))
            tests = analyze(networks, np.stack([d[r["key"]] for r, _, _ in trials]))
            for (r, why, proposal), probe in zip(trials, tests, strict=True):
                result = score(r, proposal)
                out.append(
                    {
                        "group": g,
                        "name": name,
                        "key": r["key"],
                        "drop": why,
                        "survives": robust(proposal, probe),
                        "result": result,
                    }
                )
        print(g, len(out), flush=True)
    save(HERE / "Ablacion.json", out)


if __name__ == "__main__":
    analyze_all()
