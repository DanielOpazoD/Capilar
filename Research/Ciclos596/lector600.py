"""Lee una exportación de Directa 570 de forma local, con la retirada anotada."""

import argparse
import json
from pathlib import Path

import numpy as np
from nativo594 import read

from banco596 import HERE, spatial
from decision598 import GROUPS, criterion, evidence, measure
from fisica598 import optics

MODES = ("600", "600R", "estricto")


def analyze(doc, release_us, version="600"):
    if version not in MODES:
        raise ValueError("Versión desconocida")
    out = {
        "estado": "sin cifra",
        "version": version,
        "T90_s": None,
        "retiradaUS": release_us,
        "uso": "Capilar 600 experimental, sin validación clínica",
    }
    z, q, pos, reason = read(doc, release_us)
    if reason:
        return {**out, "motivo": reason}
    x = spatial(z, q, pos)[None]
    rule = criterion()
    from inferir597 import predict

    p = np.concatenate([predict(x, i) for i in GROUPS[rule["grupo"]]], axis=1)
    q0 = optics(x)
    e = evidence(p, q0)
    if version == "estricto":
        rule["corte"] = 0.80
    if version == "600R":
        from contraste600 import conservative, extra

        rule = json.loads((HERE / "Criterio600R.json").read_text())
        check = extra(x, q0)
        out["contraste"] = round(float(check[0]), 4)
        approved = np.isfinite(conservative(e, rule, check)[0])
    t, s, base = measure(e, rule)
    out.update(
        grupo=rule["grupo"],
        centros=13,
        testigos=8,
        giroscopio=bool(np.isfinite(pos).all()),
        dispersion_s=round(float(e["err"][0]), 4),
        puntaje=round(float(s[0]), 4),
    )
    if not base[0]:
        out["motivo"] = (
            "Falta señal, concordancia entre relojes o confirmación del cruce antes del límite"
        )
    elif s[0] <= rule["corte"]:
        out["motivo"] = "El cambio de color admite otras explicaciones"
    elif version == "600R" and not approved:
        out["motivo"] = "El contraste espacial no confirma la trayectoria"
    else:
        out.update(estado="estimación experimental", T90_s=round(float(t[0]), 4))
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument(
        "--retirada-us",
        type=int,
        required=True,
        help="cameraUS del primer movimiento de retirada",
    )
    cli.add_argument("--version", choices=MODES, default="600")
    a = cli.parse_args()
    print(
        json.dumps(
            analyze(json.loads(a.archivo.read_bytes()), a.retirada_us, a.version),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    )
