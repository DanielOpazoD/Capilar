"""Solo después de fijar la decisión. Todos los videos quedan en los denominadores."""

import json, csv
import numpy as np
import torch
from banco83 import HERE, HOME
from datos83 import clips
from lector83 import measure
from inferir83 import load
from sellar83 import verify
from capturar83 import SETS
from auditoria.pares82 import score


def save(name, val):
    (HERE / (name + ".json")).write_text(
        json.dumps(val, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )


def table(rr, name):
    with (HERE / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "clave",
                "mano",
                "grupo",
                "camara",
                "guante",
                "variante",
                "intervencion",
                "inicio_real",
                "T90_real",
            ]
            + [
                label + "_" + field
                for label in ("82B", "83", "prefijo")
                for field in (
                    "T90",
                    "anuncio_desde_retirada_real",
                    "error",
                    "acierto",
                    "falso",
                )
            ]
            + ["decision83"]
        )
        for r in rr:
            fields = [
                r[k]
                for k in [
                    "key",
                    "seed",
                    "arm",
                    "camera",
                    "glove",
                    "slot",
                    "mode",
                    "start",
                    "T",
                ]
            ]
            for k in ["base", "event", "online"]:
                a = score(r, r[k])
                fields.extend(
                    [
                        a["t"],
                        r[k]["at"] - r["start"] if r[k] else None,
                        a["error"],
                        a["hit"],
                        a["fp"],
                    ]
                )
            w.writerow(fields + [r["reason"]])


def challenge(rr):
    assert len(rr) == 144
    out = {}
    for label, k in [("82B", "base"), ("83", "event"), ("online", "online")]:
        sets = [rr[i : i + 6] for i in range(0, len(rr), 6)]
        for h in sets:
            assert (
                len({r["seed"] for r in h}) == 1 and h[0]["T"] == h[2]["T"] == h[4]["T"]
            )
            assert all(r["T"] is None for r in h[1::2])
        a = [[score(r, r[k]) for r in h] for h in sets]
        d = {}
        for j, g in enumerate(["limpio", "brillo", "optico"]):
            d[g] = dict(
                n=24,
                valid=sum(p[2 * j]["valid"] for p in a),
                hits=sum(p[2 * j]["hit"] for p in a),
                early=sum(p[2 * j]["early"] for p in a),
                false=sum(p[2 * j + 1]["fp"] for p in a),
            )
        d["allThree"] = sum(all(x["hit"] for x in p[::2]) for p in a)
        d["newFPs"] = [
            r["key"]
            for r in rr
            if score(r, r[k])["fp"] and not score(r, r["base"])["fp"]
        ]
        out[label] = d
    return out


def run():
    verify()
    torch.set_num_threads(3)
    nets = load()
    for name, g in [("Lecturas", ["prueba", "testigo"]), ("Reto", ["desafio"])]:
        rr, x, v = clips({k: SETS[k] for k in g})
        assert len(rr) == (960 if name == "Lecturas" else 144)
        out, light = measure(rr, x, v, nets, True)
        save(name, rr)
        table(rr, "Comparacion" if name == "Lecturas" else "Desafio")
        np.savez(HOME / (name + ".npz"), x=x, out=out, light=light)
        if name == "Reto":
            save("Desafio", challenge(rr))
        print(name, len(rr), len(x), flush=True)


if __name__ == "__main__":
    run()
