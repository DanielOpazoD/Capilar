"""Adaptador del atlas al formato de extracción usado por capturar82."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from atlas80 import decode, segment, run, points, extract
from previo80 import engine
from lector142 import Reader as Frozen, screen, optical, reason, review, finish, message


def registered(path):
    # Así se reproduce la geometría numérica de LectorLocal72. Solo se accede
    # al rastreador. No se invoca el lector histórico en la primera pasada.
    tracker = engine().tracker
    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return None, None
    z, q = run(tracker, x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    if isinstance(p, str):
        return None, None
    return extract(path, seg, p), seg["start"]


class Reader(Frozen):
    def analyze(self, path):
        raw, start = registered(Path(path))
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
        from inferir140 import infer

        events, _ = finish(accept, starts, old, infer(x, True, False), self.policy)
        return dict(event=events[0], confirmed=True, reason=message(events[0]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Investigación local sin validación clínica"
    )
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
