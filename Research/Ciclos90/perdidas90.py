"""Diagnóstico posterior. No cambia el resultado ni el criterio de decisión."""

from collections import Counter
from evidencia90 import ROOT, CACHE, read, write
from politica82 import decide, policy, eligible, scores
import numpy as np
from motor import run, observations
import torch

torch.set_num_threads(3)
rr = read(ROOT / "r95/LecturasReto.json")
path = CACHE / "estres"
with np.load(path / "perfiles.npz") as f:
    a = observations(read(path / "registros.json"), f["x"], f["v"], f["rgb"])
    v = f["v"]
e, reason = run(85, a)
hands = {(r["seed"], r["slot"]): r for r in rr}


def inspect(r):
    i = r["idx"]
    assert bool(e[i]) == bool(r["base"])
    z = v[i]
    checks = dict(
        estado=z[7] > -0.6,
        recuperacion=z[9] > 0.30,
        dispersion=z[8] < 0.85,
        acuerdo=z[15] < 0.65,
        pico=z[17] > 0.26,
        tiempo=1 <= z[3] <= 9.55,
    )
    assert all(checks.values()) == eligible(z[None])[0]
    return dict(
        key=r["key"],
        prior=bool(r["prior"]),
        origin=bool(r["origin"]),
        withoutInherited=decide(None, r["onset"], z, policy())[1],
        margin82=float(scores(z[None])[0, policy()["route"]] - policy()["cut"]),
        failed82=[k for k, b in checks.items() if not b],
        reason85=reason[i],
    )


audit = []
for (s, j), r in hands.items():
    if j not in (0, 4):
        continue
    other = hands[s, j + 2]
    if r["event"] and not other["event"]:
        audit.append(
            dict(seed=s, moving=bool(j), before=inspect(r), after=inspect(other))
        )
stats = dict(
    losses=len(audit),
    inherited82=sum(x["before"]["origin"] for x in audit),
    after82=dict(Counter(x["after"]["withoutInherited"] for x in audit)),
    after85=dict(Counter(x["after"]["reason85"] for x in audit)),
    flags=dict(Counter(k for x in audit for k in x["after"]["failed82"])),
)
print(stats)
write(ROOT / "r95/Perdidas.json", dict(stats=stats, pairs=audit))
