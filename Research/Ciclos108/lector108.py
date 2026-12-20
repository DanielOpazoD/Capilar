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
from evidencia90 import spatial
from campo108 import ROOT, augment
from campo102 import supplement
import motor
from motor import observations
from motor108 import run, fixed, inference


class Reader:
    def __init__(self, k=None):
        verify()
        torch.set_num_threads(1)
        # Se mantiene la referencia 85. Solo se ejecuta si se solicita.
        self.k = 85 if k is None else k
        self.nets = load()

    def analyze(self, path, diagnostic=False, export=None):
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
        group = [r] + [dict(r, idx=i) for i in range(1, 8)]
        rr, x, v = prepare(
            group, *from_video(group, np.repeat(full[None], len(group), axis=0))
        )
        out, _ = measure(rr, x, v, self.nets, True)
        for item in rr:
            item.update(origin=item["base"], anchor=item["event"])
        a = observations(rr, scene(x, out, v), v, x)
        r["anchor"] = motor.run(85, a)[0][0]
        input108 = observations(
            rr[:1],
            augment(supplement(spatial(full[None]), a.x[:1], x[:1]), full[None]),
            v[:1],
            a.x[:1],
        )
        if export is not None:
            if self.k == 85:
                raise ValueError(
                    "Para exportar color se necesita un ciclo del 109 al 111"
                )
            nets, _, module = fixed(self.k)
            z, d, c, dates, *_ = inference(module, nets, input108)
            restored = np.median(c[0], axis=0).reshape(38, 13, 3) * 16.0
            with export.open("x") as stream:
                import csv

                w = csv.writer(stream)
                w.writerow(
                    [
                        "tiempo_desde_retirada_s",
                        "zona",
                        "delta_R",
                        "delta_G",
                        "delta_B",
                        "deficit_estimado",
                        "voto_cruce",
                        "fecha_estimada_s",
                        "disponible_desde_s",
                    ]
                )
                for i, frame in enumerate(restored):
                    for j, color in enumerate(frame):
                        w.writerow(
                            [
                                0.5 + 0.25 * i,
                                j,
                                *color,
                                float(np.median(d[0, :, i])),
                                float(
                                    (1 / (1 + np.exp(-z[0, :, i].clip(-60, 60)))).mean()
                                ),
                                float(np.median(dates[0, :, i])),
                                0.625 + 0.25 * i,
                            ]
                        )
        result, reasons = run(self.k, input108)
        return dict(
            origin=r["origin"], anchor=r["anchor"], event=result[0], reason=reasons[0]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="T90 experimental. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    parser.add_argument("--ciclo", type=int, choices=(85, 109, 110, 111))
    parser.add_argument(
        "--color",
        type=Path,
        help="Exportar cambios de color a un CSV nuevo para un único video",
    )
    args = parser.parse_args()
    if args.color and (len(args.videos) != 1 or args.ciclo in (None, 85)):
        parser.error("Selecciona un video y un ciclo de 109 a 111 con --color")
    reader = Reader(args.ciclo)
    for j, f in enumerate(args.videos):
        a = reader.analyze(f, diagnostic=True, export=args.color)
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
