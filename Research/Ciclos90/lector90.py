"""Interfaz experimental. Solo la toma local, sin consultas al banco ni al simulador."""

import argparse
import json
from pathlib import Path
import torch
import numpy as np
from previo80 import sense
from datos83 import prepare
from datos82 import from_video
from inferir83 import load
from lector83 import measure
from sellar83 import verify
from datos import read, scene
from evidencia90 import ROOT, spatial
import motor
from motor import observations
from motor90 import run


class Reader:
    def __init__(self, k=None):
        verify()
        torch.set_num_threads(1)
        # El candidato 91 no superó la confirmación. Solo se ejecuta si se solicita.
        self.k = 85 if k is None else k
        self.nets = load()

    def analyze(self, path, diagnostic=False):
        row, full = sense(Path(path))
        if full is None:
            detail = None
            reason = row.get("reason") or "sin perfil"
            if diagnostic and not row["event"]:
                from entrada.diagnostico import decode, diagnose

                obs = diagnose(*decode(path))
                candidate = obs["candidatosMovimientoS"]["visibilidad"]
                available = (
                    None if candidate is None else obs["duracionObservadaS"] - candidate
                )
                detail = dict(
                    movimientoPosibleS=candidate,
                    segundosPosteriores=available,
                    referencia=obs["reposo"],
                    flujoLocalS=obs["candidatosMovimientoS"]["primerPasoConjunto"],
                    alcance="Solo movimiento. La retirada y el tejido no están confirmados.",
                )
                if obs["ventanas"]["duracionTotalInsuficiente"] or (
                    available is not None
                    and available < obs["ventanas"]["requisitoPosteriorS"]
                ):
                    reason = "Observación insuficiente para este lector. Hace falta reposo y unos diez segundos tras soltar."
                elif candidate is not None:
                    reason = "Posible retirada sin perfil de seguimiento confirmado."
            return dict(
                diagnostic=detail,
                origin=row["event"],
                anchor=row["event"],
                event=row["event"],
                reason=reason,
            )
        r = dict(idx=0, prior=row["event"], onset=float(row["seg"]["start"]))
        # Force the batch kernels of the legacy tree inputs. With a single
        # profile, a small numeric change can flip a split in 82B.
        group = [r, dict(r, idx=1)]
        rr, x, v = prepare(group, *from_video(group, np.repeat(full[None], 2, axis=0)))
        rr, x, v = rr[:1], x[:1], v[:1]
        out, _ = measure(rr, x, v, self.nets, True)
        r.update(origin=r["base"], anchor=r["event"])
        a = observations(rr, scene(x, out, v), v, x)
        r["anchor"] = motor.run(85, a)[0][0]
        observations90 = observations(rr, spatial(full[None]), v, a.x)
        result, reasons = run(self.k, observations90)
        return dict(
            origin=r["origin"], anchor=r["anchor"], event=result[0], reason=reasons[0]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="T90 experimental. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    parser.add_argument("--ciclo", type=int, choices=(85, 90, 91, 92, 93, 94))
    args = parser.parse_args()
    reader = Reader(args.ciclo)
    for j, f in enumerate(args.videos):
        a = reader.analyze(f, diagnostic=True)
        print(
            json.dumps(
                dict(
                    toma=j + 1,
                    ciclo="82B" if reader.k == 82 else reader.k,
                    experimental=True,
                    T90=(a["event"] or {}).get("t90"),
                    motivo=a["reason"],
                    entrada=a.get("diagnostic"),
                ),
                ensure_ascii=False,
            )
        )
