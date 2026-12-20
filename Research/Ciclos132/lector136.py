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

from datos114 import saturation
from sello136 import check
from bancos132 import ROOT as HERE, earlier
from rasgos133 import features, add134
from puerta135 import calculate, emit, message
from inferir134 import infer as infer134, load as nets134
from pesos128 import load as load128
from inferir128 import infer as added
from pesos122 import load as load122
from inferir122 import infer


class Reader:
    def __init__(self):
        check()
        verify()
        torch.set_num_threads(1)
        self.nets = load()
        self.params = read(HERE / "r135/Politica.json")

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
                prev=row["event"],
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
        _, prev, p, _ = earlier(input108, saturation(full[None]))
        u = infer(load122(), input108.x)
        w = added(load128(), input108.x)
        new = infer134(nets134(), input108.x)
        data, _, current = features(
            input108.origin, input108.anchor, prev, input108.start, p, u, w, input108.x
        )
        data.update(add134(new))
        proposal = calculate(data, self.params)
        event = emit(input108.start, proposal)[0]
        q = new["q"][0, 21, 1:]
        return dict(
            origin=r["origin"],
            anchor=r["anchor"],
            prev=current[0],
            event=event,
            reason=message(event),
            diagnostic=dict(
                pesos=proposal["weights"][0].round(5).tolist(),
                pronosticoDesdeCentro5_75s=dict(
                    horizontes=[0.5, 1, 2],
                    recuperacionPorcentaje=(100 * (1 - q[:, 1])).round(2).tolist(),
                    bandaNominal80=(100 * (1 - q[:, [2, 0]])).round(2).tolist(),
                    soloInvestigacion=True,
                ),
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Lector experimental fuera de la app. Sin validación clínica."
    )
    parser.add_argument("videos", nargs="+", type=Path)
    reader = Reader()
    for i, path in enumerate(parser.parse_args().videos):
        result = reader.analyze(path, True)
        print(
            json.dumps(
                dict(
                    toma=i + 1,
                    investigacion=True,
                    T90=message(result["event"])
                    if result["event"]
                    else result["reason"],
                    motivo=result["reason"],
                    diagnostico=result["diagnostic"],
                ),
                ensure_ascii=False,
            )
        )
