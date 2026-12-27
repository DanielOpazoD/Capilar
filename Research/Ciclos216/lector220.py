"""Lector retrospectivo de investigación. Mismo registro e inicio que el 214."""

import numpy as np
from datos186 import transform
from atlas181 import detail
import lector214
from inferir216 import infer
from rescate217 import predict


def augment(rows, x, geometry, starts):
    q = infer(x)
    b = np.array([bool(r["214"]) for r in rows])
    date = np.array([r["proposal214"] for r in rows])
    clocks = np.array([r["dates"] for r in rows])
    s = np.array([r["score214"] for r in rows])
    choose, when, risks, score = predict(x, q, b, date, s, clocks)
    for i, r in enumerate(rows):
        ok = bool(geometry[i] and choose[i])
        r["220"] = (
            dict(onset=float(starts[i]), at=float(starts[i] + 9.9), t90=float(when[i]))
            if ok
            else None
        )
        r["route220"] = (
            "geometría"
            if not geometry[i]
            else "común"
            if b[i] and ok
            else "veto"
            if b[i]
            else "rescate"
            if ok
            else "abstención"
        )
        r.update(
            confidence=risks[i].tolist(),
            score=float(score[i]),
            proposal=float(when[i]),
            forecast=q[i, :, :42].tolist(),
        )
    return rows


def emit(a, x, geom, starts):
    return augment(lector214.emit(a, x, geom, starts), x, geom, starts)


def process(raw, x, h, g, start):
    rows = lector214.process(raw, x, h, g, start)
    return augment(rows, transform(detail(raw)), [True] * len(x), start)


def analyze(path):
    from local142 import registered
    from sello220 import verify
    import torch

    torch.set_num_threads(1)
    verify()
    r = lector214.analyze(path)
    if "score214" not in r:
        return dict(r, route220=r["route214"], **{"220": None})
    raw, onset = registered(path)
    if raw is None:
        return dict(r, route220="registro irreproducible", **{"220": None})
    return augment([r], transform(detail(raw[None])), [True], [onset])[0]


def display(r, key):
    entry = r.get(key)
    if not entry:
        return "Sin cifra · " + r.get(
            "route220", r.get("reason", "evidencia insuficiente")
        )
    if entry["t90"] >= 8:
        return "≥8 s"
    return f"{entry['t90']:.2f} s"


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    from prefijos219 import capture, decode
    from cierres219 import point
    from sello220 import verify

    p = argparse.ArgumentParser()
    p.add_argument("archivo", type=Path)
    p.add_argument(
        "--hasta",
        type=float,
        help="Examinar solamente un prefijo en segundos desde el comienzo del video",
    )
    args = p.parse_args()
    verify()
    print("Investigación · T90 de color desde la retirada")
    try:
        data = decode(args.archivo, 40 if args.hasta is None else args.hasta)
        seq = point(capture(data))
    except ValueError as err:
        p.exit(message="Sin cifra · " + str(err) + "\n")
    print("219 progresivo ·", display(seq, "219"), f"· {seq['n']} cierres")
    if seq["219"]:
        event = seq["219"]
        print(
            f"Confirmación {event['at'] - event['onset']:.3f} s después de la retirada estimada"
        )
    if not seq["n"]:
        from movimiento220 import localize

        motion = localize(*data[:2])
        if motion:
            detail = (
                "con apoyo del rastreador"
                if motion["supported"]
                else "sin apoyo anatómico suficiente"
            )
            print(
                f"Movimiento candidato en el segundo {motion['motion']:.3f} del archivo · {detail}"
            )
            print("La transición por sí sola no confirma retirada ni recuperación.")
    if args.hasta is None:
        if data[0][-1] < 9.9:
            print("220 retrospectivo · Sin cifra · duración insuficiente")
        else:
            print("220 retrospectivo ·", display(analyze(args.archivo), "220"))
