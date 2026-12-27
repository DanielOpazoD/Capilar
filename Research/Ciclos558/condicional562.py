"""Diagnóstico de la deriva en los cinco paneles. Las estimaciones de T90 quedan intactas."""

import json

import numpy as np

from auditoria562 import optics
from nuevos562 import R
from paneles558 import HERE, NEW


def combine(d):
    result = {}
    for key in ["todos", "fondoDisponible", "sinFondo"]:
        a = [v[key] for v in d.values()]
        n = [v["archivos"] for v in a]
        result[key] = dict(
            archivos=sum(n),
            errores={
                k: float(np.average([v["errores"][k] for v in a], weights=n))
                for k in a[0]["errores"]
            },
        )
    return result


def main():
    initial = json.loads((HERE / "Optica562.json").read_text())
    out = {}
    for group, names in [("examen", NEW), ("replicas", R)]:
        d = {}
        for name in names:
            d[name] = optics(name, conditional=True)
            if name in initial:
                for k, v in d[name].items():
                    for field, old in initial[name]["contrafactual"][k][
                        "errores"
                    ].items():
                        assert abs(old - v["errores"][field]) < 1e-9
            print(name, d[name]["todos"], flush=True)
        out[group] = dict(detalle=d, agregado=combine(d))
        print(group, out[group]["agregado"], flush=True)
    (HERE / "Condicional562.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
