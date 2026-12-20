"""El examen 149 no interviene en la elección."""

import sys
import numpy as np
import torch
from bancos144 import PAST, stack, votes, policy142, write, ROOT
from referencias144 import historic
from confirmar147 import observe, learn, decide
from reloj147 import train


def main(dry):
    torch.set_num_threads(1)
    old, h, o = stack("old"), stack("140"), historic()
    z = h if dry else stack("146")
    obs = observe(z, o, h, votes(), policy142()["gate"])
    gate, tests = learn(obs, old)
    a, _ = decide(obs, gate)
    clock, report = train(old, h, z, o, a)
    for k, r in tests["results"].items():
        print(
            k,
            r["oof"]["recent"]["fp"],
            r["result"]["all"]["valid"],
            r["result"]["recentSlow"]["valid"],
            flush=True,
        )
    print("choice", tests["choice"], tests["persistent"], flush=True)
    for k in ("prior", "legacy", clock["name"]):
        print(k, report["results"][k], flush=True)
    if not dry:
        write(ROOT / "r147/Confirmacion.json", tests)
        write(ROOT / "r147/Relojes.json", report)
        write(
            ROOT / "r147/Politica.json",
            dict(
                gate=gate,
                clock=clock,
                profiles=int(len(a)),
                hands=int(len(np.unique(old["hand"]))),
                banks=PAST,
            ),
        )


if __name__ == "__main__":
    main("--ensayo" in sys.argv)
