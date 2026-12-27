"""Comparación exploratoria posterior al examen con selectores separados."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import politica81 as rule
import selector81 as sel
from datos81 import unpack
from evaluar61 import score, stats
from sellar81 import verify
from tejido81 import physical


def inputs(p, e, family, direct):
    # Replicar tres semillas para igualar el formato, sin crear evidencia adicional.
    index = list(range(3 * family, 3 * family + 3)) * 4
    u = e[:, index].copy()
    if not direct:
        # Sin información del pronóstico, superar el filtro de signo con una
        # constante positiva idéntica en todas las filas y dejar ruido en cero.
        u.fill(0)
        u[..., 1] = 1e-9
    return p[:, index], u


def run():
    verify()
    r, z, p, e, phys = sel.loaded("desarrollo")
    more = sel.loaded("ampliado")
    r += more[0]
    z, p, e, phys = [np.concatenate(pair) for pair in zip((z, p, e, phys), more[1:])]
    with np.load(sel.HOME / "inspeccion.npz") as d:
        t, train, cal = (d[k] for k in ("t", "train", "cal"))
    assert r == json.loads((sel.HOME / "etiquetas.json").read_text())
    assert len(r) == len(t) and not (train & cal).any()
    rr, x, zz, pp, ee = unpack("examen81")
    assert not {a["seed"] for a in rr} & {a["seed"] for a in r}
    optical = physical(x)
    out = {}
    for label, family, direct in [
        ("base", 0, False), ("auxiliar", 1, False),
        ("interno", 2, False), ("directo", 2, True)
    ]:
        q, u = inputs(p, e, family, direct)
        features, c, _ = sel.basis(z, q, u, phys)
        w = sel.fit(features[train], c[train], t[train])
        v = sel.votes(z, q, u, phys, w)
        with TemporaryDirectory() as temp, patch.object(rule, "HOME", Path(temp)):
            np.savez(rule.HOME / "inspeccion.npz", v=v, t=t, cal=cal)
            (rule.HOME / "etiquetas.json").write_text(json.dumps(r))
            policy = rule.candidates()[0]
        q, u = inputs(pp, ee, family, direct)
        v = sel.votes(zz, q, u, optical, w)
        scored = []
        for a in rr:
            i = a["idx"]
            event, _ = rule.decide(a["base"], a["onset"], None if i is None else v[i], policy)
            scored.append((a, score(a, event)))
        main = [pair for pair in scored if pair[0]["group"] != "inversion"]
        out[label] = dict(policy=policy, main=stats(main),
                          slow=stats([a for a in main if (a[0]["T"] or 0) >= 6]),
                          inversion=stats([a for a in scored if a[0]["group"] == "inversion"]))
        print(label, out[label]["main"], flush=True)
    Path(__file__).with_name("Ablacion.json").write_text(json.dumps(out, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    run()
