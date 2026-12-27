"""Réplica prospectiva tras ver los errores de transferencia de 573."""

import numpy as np
from criterio573 import criteria as first


def criteria(x, p):
    r = first(x, p)
    # El modelo de ángulo debe predecir mejor que la referencia plana durante el reposo.
    improvement = 1 - x[:, 0, 51] / np.maximum(0.00001, x[:, 0, 50])
    color = 1 + x[:, :, 55] / np.maximum(0.10, -x[:, 0:1, 55])
    green = 1 - x[:, :, 57] / np.maximum(0.10, x[:, 0:1, 57])
    agreement = np.sqrt(np.mean((green - color) ** 2, axis=1))
    last = np.where(green < 0.9, np.arange(81), -1).max(1)
    end = (last + 1) * 0.1
    # Los dos canales ópticos están correlacionados. El contraste se exige como corroboración,
    # sin combinar supuestas probabilidades independientes. El giro sí procede de otro sensor.
    middle = (color > 0.15) & (color < 0.85)
    scatter = np.where(middle, x[:, :, 59], 0).max(1)
    ok = r["emit"]
    reason = r["reason"].copy()
    for label, test in [
        ("giro sin beneficio en reposo", improvement > 0.35),
        ("zonas no concordantes", (middle.sum(1) >= 3) & (scatter < 0.065)),
        (
            "verde incompatible",
            (x[:, 0, 57] > 0.2)
            & (agreement < 0.06)
            & (green[:, -5:].mean(1) > 0.915)
            & (last >= 0)
            & (last <= 77),
        ),
        (
            "relojes sin acuerdo",
            (abs(r["internal"] - r["crossing"]) < 0.4)
            & (abs(r["internal"] - end) < 0.50),
        ),
    ]:
        reason[ok & ~test] = label
        ok = ok & test
    return dict(
        r,
        emit=ok,
        reason=reason,
        candidate=np.where(ok, r["internal"], np.nan),
        improvement=improvement,
        dispersion=scatter,
        green=end,
        agreement=agreement,
    )


if __name__ == "__main__":
    import argparse, json
    from pathlib import Path
    from directa573 import observe
    from inferir573 import infer

    parser = argparse.ArgumentParser(
        description="Solo control de calidad de una serie 570 con retirada externa"
    )
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--retirada-us", required=True, type=int)
    args = parser.parse_args()
    out = {"uso": "Laboratorio, sin validación clínica", "t90": None, "candidato": None}
    try:
        x, meta = observe(json.loads(args.archivo.read_text()), args.retirada_us)
        out.update(meta)
        r = criteria(x[None], infer(x[None]))
        out.update(
            estado=str(r["reason"][0]),
            mejoraReposo=round(float(r["improvement"][0]), 4),
        )
        if r["emit"][0]:
            out.update(candidato=round(float(r["candidate"][0]), 3))
    except (
        KeyError,
        TypeError,
        ValueError,
        AssertionError,
        IndexError,
        OverflowError,
    ) as e:
        out["estado"] = str(e) or "Serie inválida"
    print(json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2))
