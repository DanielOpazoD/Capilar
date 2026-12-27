"""Cuántos casos filtra cada condición, sin volver a seleccionar cortes."""

import numpy as np
from bancos138 import ROOT, CACHE, load_np, write, read, folder, NEW, names
from desarrollo139 import stack
from confirmar139 import evidence, confirm
from verificar143 import suffix


def development():
    f = evidence(stack("140"), np.load(CACHE / "testigos.npy"))
    policy = read(ROOT / "r141/Politica.json")["gate"]
    admit, margin = confirm(f, policy)
    z = stack("old")
    keys = z["ids"] == "9a24edb2f0dad5060758b6bb"
    keys |= np.char.startswith(z["ids"], "3f64784ff6561c0")
    assert keys.sum() == 2
    return [
        dict(
            hand=int(z["hand"][i]),
            key=str(z["ids"][i]),
            confirmed=bool(admit[i]),
            terminal=float(f["terminal"][i]),
            split=float(f["split"][i]),
            margin=float(margin[i]),
        )
        for i in np.flatnonzero(keys)
    ]


def audit(k):
    name = names[k]
    rows = read(ROOT / "r143" / ("Lecturas" + suffix[name] + ".json"))
    labels = load_np(CACHE / "trayectorias" / (name + ".npz"))
    lookup = {key: ix for ix, key in enumerate(labels["keys"])}

    def select(sub):
        v = [r for r in sub if r["idx"] is not None]
        confirm = [r for r in v if r["diagnostic"]["persistent"]]
        eligible = [r for r in v if r["diagnostic"]["margin"] > 0]
        return dict(
            n=len(sub),
            hands=len(set(r["seed"] for r in sub)),
            profiles=len(v),
            sustained=len(confirm),
            aboveMargin=len(eligible),
            both=sum(bool(r["event"]) for r in sub),
            emittedHands=len({r["seed"] for r in sub if r["event"]}),
        )

    controls = [r for r in rows if r["T"] is None]
    stops = [
        r
        for r in controls
        if labels["hasBlanching"][lookup[r["key"]]]
        and 0.89 <= np.max(labels["recovery"][lookup[r["key"]]]) < 0.9
    ]
    return dict(
        all=select([r for r in rows if r["T"]]),
        slow=select([r for r in rows if 6 <= (r["T"] or 0) < 8]),
        controls=select(controls),
        stops89=select(stops),
    )


if __name__ == "__main__":
    write(
        ROOT / "r143/Diagnostico.json",
        dict(historical=development(), test={names[k]: audit(k) for k in NEW}),
    )
