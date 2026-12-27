"""Comparación por identidad de la tercera regla, sin seleccionar por la respuesta correcta."""

import json

import numpy as np
import torch
from base74 import DEV
from capas66 import save, sha
from evaluar61 import score

from bancos75 import HERE
from contraluz75 import robust, trial
from evaluar75 import split
from evaluar_b75 import GROUP, MAIN, judge
from inferir75 import load
from politica_c75 import FROZEN, verify
from referencia75 import PRIOR, get


def analyze(g, nets):
    rows = judge(g)
    extra = [r for r in rows if r["why"] == "juez de color"]
    if extra:
        xs = get(g)[1]
        tests = trial(nets, np.stack([xs[r["index"]] for r in extra]))
        for r, v in zip(extra, tests, strict=True):
            r["inverse"] = v
            r["secondary"] = r["new"]
            if not robust(r["d"], v):
                r.update(new=None, why="iluminación alternativa")
                r["75"] = score(r, None)
    return rows


def block(rows, boot=False):
    out = split(rows, boot)
    for v in out.values():
        v["75C"] = v.pop("75")
    return out


def main():
    verify()
    torch.set_num_threads(2)
    nets = load()
    source = {g: analyze(g, nets) for g in (*DEV, *PRIOR, *MAIN, GROUP)}
    totals = {g: block(r, g == GROUP) for g, r in source.items()}
    for label, groups in [
        ("pruebas75", MAIN),
        ("anteriores", PRIOR),
        ("desarrollo", DEV),
    ]:
        totals[label] = block(sum([source[g] for g in groups], []))
    allrows = sum(source.values(), [])
    affected = [
        dict(
            group=r["group"],
            name=r["name"],
            key=r["key"],
            t=r["secondary"]["t90"],
            baseline=r["d"]["t"],
            kept=bool(r["new"]),
            trials=r["inverse"],
        )
        for r in allrows
        if r.get("inverse")
    ]
    keys = {(r["group"], r["name"], r["key"]) for r in allrows}
    assert len(keys) == len(allrows) == 39392
    same = json.loads((HERE / "ResultadosB.json").read_text())["groups"]
    assert all(same[g][k]["74B"] == z[k]["74B"] for g, z in totals.items() for k in z)
    safe = not any(s["newFP"] for group in totals.values() for s in group.values())
    a, b = [totals[GROUP]["ordinarios"][k] for k in ("74B", "75C")]
    passed = (
        safe
        and b["valid"] > a["valid"]
        and b["hit"] > a["hit"]
        and b["mae"] <= a["mae"]
    )
    out = dict(
        policy=sha(FROZEN), passed=passed, safety=safe, groups=totals, affected=affected
    )
    save(HERE / "ResultadosC.json", out)
    print("seguridad", safe, "aprobado", passed)
    for g in ("pruebas75", "anteriores", "desarrollo", GROUP):
        print(
            g,
            [
                (k, v["added"]["valid"], v["added"]["hit"], len(v["newFP"]))
                for k, v in totals[g].items()
            ],
        )


if __name__ == "__main__":
    main()
