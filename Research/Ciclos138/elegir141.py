"""Fijar una política de confirmación y un reloj con los bancos anteriores."""

import numpy as np
import torch
from bancos138 import folder, ROOT, CACHE, PAST, write
from desarrollo139 import stack, summary
from confirmar139 import evidence, old_votes, train, confirm
from reloj141 import train as fit_time


def choose(old, z, votes, save=True):
    assert len(old["t"]) == len(z["level"]) == len(votes)
    f = evidence(z, votes)
    gate, report = train(f, old)
    accepted, _ = confirm(f, gate)
    print("sustained", report["initial"]["all"], "gate", report["choice"], flush=True)
    print("base", summary(old, old["anchor"]), flush=True)
    clock, table = fit_time(z, old, accepted)
    for k in ["prior", "hybrid", clock["name"]]:
        print(k, table["results"][k]["all"], table["results"][k]["slow"], flush=True)
    if save:
        write(ROOT / "r139/Confirmacion.json", report)
        write(ROOT / "r141/Relojes.json", table)
        write(
            ROOT / "r141/Politica.json",
            dict(
                gate=gate,
                clock=clock["name"],
                models=clock["models"],
                profiles=len(old["t"]),
                hands=len(np.unique(old["hand"])),
            ),
        )


if __name__ == "__main__":
    torch.set_num_threads(1)
    # La matriz es fija y se vuelve a extraer si no se preparó previamente.
    if not (CACHE / "testigos.npy").exists():
        np.save(CACHE / "testigos.npy", old_votes())
    choose(stack("old"), stack("140"), np.load(CACHE / "testigos.npy"))
