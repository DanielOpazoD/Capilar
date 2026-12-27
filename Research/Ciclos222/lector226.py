"""Lector retrospectivo de investigación. Mismo registro e inicio que el 214."""

import numpy as np
from datos186 import transform
from atlas181 import detail
import lector220
from inferir223 import infer
from optica225 import predict


def augment(rows, x, geometry, starts):
    q = infer(x)
    b = np.array([bool(r["214"]) for r in rows])
    date = np.array([r["proposal214"] for r in rows])
    clocks = np.array([r["dates"] for r in rows])
    s = np.array([r["score214"] for r in rows])
    older = np.array([r["confidence"] for r in rows])
    t2 = np.array([r["proposal"] for r in rows])
    choose, when, risks = predict(x, q, b, date, s, clocks, older, t2)
    for i, r in enumerate(rows):
        ok = bool(geometry[i] and choose[i])
        r["226"] = (
            dict(onset=float(starts[i]), at=float(starts[i] + 9.9), t90=float(when[i]))
            if ok
            else None
        )
        r["route226"] = (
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
            checks226=risks[i].tolist(),
            proposal226=float(when[i]),
            forecast=q[i, :, :42].tolist(),
        )
    return rows


def emit(a, x, geom, starts):
    return augment(lector220.emit(a, x, geom, starts), x, geom, starts)


def process(raw, x, h, g, start):
    rows = lector220.process(raw, x, h, g, start)
    return augment(rows, transform(detail(raw)), [True] * len(x), start)


def analyze(path):
    from local142 import registered
    from sello226 import verify
    import torch

    torch.set_num_threads(1)
    verify()
    r = lector220.analyze(path)
    if "confidence" not in r:
        return dict(r, route226=r["route220"], **{"226": None})
    raw, onset = registered(path)
    if raw is None:
        return dict(r, route226="registro irreproducible", **{"226": None})
    return augment([r], transform(detail(raw[None])), [True], [onset])[0]


def display(r, key):
    entry = r.get(key)
    if not entry:
        return "Sin cifra · " + r.get(
            "route226", r.get("reason", "evidencia insuficiente")
        )
    if entry["t90"] >= 8:
        return "≥8 s"
    return f"{entry['t90']:.2f} s"


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    from anatomia222 import analyze as motion, c
    from sello226 import verify

    p = argparse.ArgumentParser(description="Capilar 226 de investigación")
    p.add_argument("archivo", type=Path)
    args = p.parse_args()
    verify()
    print("Investigación · T90 del color del pulpejo")
    try:
        t, x = c.atlas80.decode(args.archivo)
        r = (
            analyze(args.archivo)
            if t[-1] >= 9.9
            else {"route226": "duración insuficiente"}
        )
        print(display(r, "226"))
        if not r.get("226"):
            z = motion(t, x)
            if z["t"] is not None:
                print(
                    f"Movimiento candidato a {z['t']:.3f} s desde el primer cuadro. Es una marca del video, no el T90."
                )
                if z["accepted"]:
                    u, v = z["focused"]["xy"]
                    print(
                        f"Posible pulpejo en ({u}, {v}) de 48 × 80, con origen superior izquierdo."
                    )
                else:
                    print("Identidad del pulpejo sin confirmar.")
            print(
                "Para repetir, graba en vertical 1–2 s con el pulpejo descubierto antes de comprimir. Mantén la cámara y el dedo quietos durante 10 s tras soltar. Conserva el original."
            )
    except ValueError as err:
        p.exit(2, "Sin cifra · " + str(err) + "\n")
