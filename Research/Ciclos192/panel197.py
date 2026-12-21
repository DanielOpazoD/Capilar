"""Panel local con las 48 manos de transferencia, sin seleccionar ejemplos."""

import json
from pathlib import Path

root = Path(__file__).resolve().parent


def load(name):
    return json.loads((root / (name + ".json")).read_text())


result = load("Resultado")
pairs = {}
for r in load("Transferencia"):
    x = dict(
        T=r["T"],
        group=r["group"],
        time=r["196"]["t90"] if r["196"] else None,
        y=r["curves"][0] if "curves" in r else None,
    )
    pairs.setdefault(r["seed"], []).append(x)
assert len(pairs) == 48
for rr in pairs.values():
    assert len(rr) == 4 and len({(r["T"], r["group"]) for r in rr}) == 4
    assert len(set(r["T"] for r in rr)) == 2
    rr.sort(key=lambda x: x["group"])
data = dict(
    contrast={
        k: g["versions"]["196"]
        for k, g in load("Contraste")["summary"]["groups"].items()
    },
    sets=result["sets"],
    promote=result["promote"],
    arms=load("Brazos")["groups"]["estres"],
    pairs=list(pairs.values()),
)
out = (
    (root / "Panel.in.html")
    .read_text()
    .replace("__DATA__", json.dumps(data, allow_nan=False, separators=(",", ":")))
)
(root / "Panel.html").write_text(out)
