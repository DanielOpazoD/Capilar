"""Lector experimental local. Nunca emite una fecha si falta confirmación."""

import argparse
from pathlib import Path
import json
import numpy as np
import torch
from atlas80 import observe
from datos82 import compact
from campo138 import augment
from campo102 import supplement
from confirmar139 import confirm, evidence, witnesses, sustained
from inferir140 import infer
from reloj141 import time_after_confirmation
from bancos138 import ROOT, read
from puerta135 import message


def optical(raw):
    # El codificador sólo necesita reposo y densidades. Ningún reloj histórico.
    return augment(
        supplement(
            np.zeros((len(raw), 38, 96), "f"),
            np.zeros((len(raw), 38, 37), "f"),
            compact(raw),
        ),
        raw,
    )


def screen(x, policy):
    observed = infer(x)
    f = evidence(observed, witnesses(x))
    accept, margin = confirm(f, policy["gate"])
    return accept, margin, f


def finish(accept, start, old, z, policy):
    dated = time_after_confirmation(
        accept, z, old, dict(name=policy["clock"], models=policy["models"])
    )
    events = [None] * len(accept)
    clocks = [None] * len(accept)
    for r in dated:
        i = r["row"]
        events[i] = dict(onset=float(start[i]), at=float(start[i]) + 9.9, t90=r["t90"])
        clocks[i] = r["clocks"]
    assert all(bool(e) == bool(a) for e, a in zip(events, accept, strict=True))
    return events, clocks


def reason(f, i, margin):
    if f["terminal"][i] > 0.10:
        return "El color estimado no sostiene el 90 % en las últimas tres ventanas"
    if f["split"][i] <= 0:
        return "Las dos zonas de comprobación no corroboran el cambio"
    if not sustained(f)[i]:
        return "Recuperación sin corroboración suficiente"
    if margin[i] <= 0:
        return "Evidencia insuficiente frente a los controles"
    return "Confirmación óptica"


def review(path):
    # Sólo se llama tras confirmar. Conserva el tratamiento numérico del 85.
    from previo80 import sense
    from datos83 import prepare
    from datos82 import from_video
    from inferir83 import load
    from lector83 import measure
    from datos import scene
    from evidencia90 import spatial
    from motor import observations, run
    from datos114 import saturation
    from bancos138 import legacy, summarize
    from inferir134 import infer as infer134, load as nets134

    row, full = sense(path)
    if full is None:
        raise ValueError("No se reprodujo el seguimiento inicial")
    group = [
        dict(idx=i, prior=row["event"], onset=float(row["seg"]["start"]))
        for i in range(8)
    ]
    rr, x, v = prepare(group, *from_video(group, np.repeat(full[None], 8, axis=0)))
    out, _ = measure(rr, x, v, load(), True)
    for r in rr:
        r.update(origin=r["base"], anchor=r["event"])
    a = observations(rr, scene(x, out, v), v, x)
    rr[0]["anchor"] = run(85, a)[0][0]
    img = augment(supplement(spatial(full[None]), a.x[:1], x[:1]), full[None])
    b = observations(rr[:1], img, v[:1], a.x[:1])
    old, _, _ = summarize(
        legacy(b, saturation(full[None])), infer134(nets134(), b.x), b.x
    )
    return b.start, old, full


class Reader:
    def __init__(self):
        from sello142 import check
        from sellar83 import verify

        check()
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r141/Politica.json")

    def analyze(self, path):
        raw, start = observe(Path(path))
        if raw is None:
            return dict(
                event=None,
                confirmed=False,
                reason="Seguimiento o duración insuficientes",
            )
        x = optical(raw[None])
        accept, margin, f = screen(x, self.policy)
        if not accept[0]:
            return dict(event=None, confirmed=False, reason=reason(f, 0, margin))
        starts, old, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return dict(
                event=None, confirmed=False, reason="Seguimiento no reproducible"
            )
        z = infer(x, True, False)
        events, _ = finish(accept, starts, old, z, self.policy)
        return dict(event=events[0], confirmed=True, reason=message(events[0]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Investigación sin validación clínica")
    p.add_argument("videos", type=Path, nargs="+")
    reader = Reader()
    for i, path in enumerate(p.parse_args().videos, 1):
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            a = reader.analyze(path)
            output = dict(toma=i, confirmado=a["confirmed"], resultado=a["reason"])
        except ValueError as error:
            output = dict(toma=i, confirmado=False, resultado=str(error))
        print(json.dumps(dict(investigacion=True, **output), ensure_ascii=False))
