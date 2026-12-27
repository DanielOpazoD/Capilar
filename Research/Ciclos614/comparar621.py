"""Elección de lector y comprobación de alarmas por toma en bancos abiertos."""

import json

import numpy as np
from evaluar612 import load, verify

from decision621 import restrict
from evaluar618 import PLAN as OLD
from evaluar618 import WORK, measures
from evaluar619 import PLAN, PLAN620


def replay():
    summary = {}
    plans = {**OLD, **PLAN, **PLAN620}
    for name in plans:
        rows, b, _ = load(WORK, name, "612R", plan=plans)
        with np.load(WORK / f"{name}_indicadores.npz") as f:
            old = dict(f)
        with np.load(WORK / f"{name}_616.npz") as f:
            new = dict(f)
        # Usar las cifras originales de 618 antes de corregir por cámara.
        # El ajuste posterior solo retira lecturas, nunca añade otra.
        d = np.load(WORK / f"{name}_618.npy")
        picked = restrict(b, d, old, new)
        verify(rows, picked)
        r = measures(rows, picked, b)
        summary[name] = {
            k: r[k]
            for k in ("fpNuevo", "anticipaNueva", "fpEvitado", "anticipaEvitada")
        }
        summary[name].update(
            {k: r["tramos"]["todas"][k] for k in ("ganadas", "perdidas")}
        )
    return summary


def choose(report, prior):
    worlds = ("normal", "adaptada")

    def balance(key):
        return sum(report[w]["modelos"][key]["u2"] for w in worlds) / 2

    def safe(key):
        a = [report[w]["modelos"][key] for w in worlds]
        if key == "621":
            a.extend(prior.values())
        return all(m["fpNuevo"] == m["anticipaNueva"] == 0 for m in a)

    def delta(key, bank):
        cmp = report[bank][key + "vs617S"]
        return cmp["maeComun"] - cmp["maeComun617S"]

    options = ["612R", "617S", "617T", "621S", "621"]
    valid = {
        k: safe(k)
        and (
            k not in ("621", "621S")
            or (delta(k, "normal") <= 0.005 and delta(k, "tono621") < 0)
        )
        for k in options
    }
    return {
        "lector": max((k for k in options if valid[k]), key=balance),
        "elegible": valid,
        "balance": {k: balance(k) for k in options},
        "cambioErrorOrdinario_s": {k: delta(k, "normal") for k in ("621", "621S")},
        "cambioErrorTono_s": {k: delta(k, "tono621") for k in ("621", "621S")},
    }


if __name__ == "__main__":
    s = replay()
    report = json.loads((WORK / "Resultados621.json").read_text())
    verdict = choose(report, s)
    print(json.dumps(verdict, indent=2))
    (WORK / "Decision621.json").write_text(
        json.dumps({"decision": verdict, "retrospectiva": s}, allow_nan=False, indent=2)
        + "\n"
    )
