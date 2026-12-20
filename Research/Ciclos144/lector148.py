"""Una toma. Confirmación independiente de la extrapolación y los relojes."""

from pathlib import Path
import argparse, json
import numpy as np
import torch
from bancos144 import ROOT, read, policy142
from local142 import registered
from lector142 import optical, review, message
from inferir146 import infer
from inferir140 import infer as infer140
from confirmar139 import witnesses
from referencias144 import optics
from confirmar147 import observe, decide
from reloj147 import finish


def screen(x, policy):
    assert not x[:, :, :172].any()
    h = infer140(x)
    z = infer(x, False, False)
    o = optics(x)
    obs = observe(z, o, h, witnesses(x), policy142()["gate"])
    a, m = decide(obs, policy["gate"])
    return a, m, obs, o


def reason(obs, i, m):
    if i is None:
        return "Sin seguimiento"
    if obs["terminal"][i] > 0.1:
        return "La recuperación no alcanza el 90 % en las tres ventanas"
    if not obs["persistent"][i]:
        return "Falta persistencia o corroboración entre fuentes"
    if m[i] <= 0:
        return "Margen insuficiente frente a los controles"
    return "Recuperación confirmada"


class Reader:
    def __init__(self):
        from sello148 import check
        from sello142 import check as check142
        from sellar83 import verify

        check()
        check142()
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r147/Politica.json")

    def analyze(self, path):
        raw, start = registered(Path(path))
        if raw is None:
            return dict(
                event=None,
                confirmed=False,
                reason="Sin seguimiento o duración insuficiente",
            )
        x = optical(raw[None])
        x[:, :, :172] = 0
        a, m, obs, o = screen(x, self.policy)
        if not a[0]:
            return dict(event=None, confirmed=False, reason=reason(obs, 0, m))
        starts, old, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return dict(
                event=None, confirmed=False, reason="Seguimiento no reproducible"
            )
        h = infer140(x, True, False)
        z = infer(x, True, False)
        e, _ = finish(a, starts, old, h, z, o, self.policy["clock"])
        return dict(event=e[0], confirmed=True, reason=message(e[0]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Investigación de color, sin validación clínica"
    )
    p.add_argument("videos", type=Path, nargs="+")
    args = p.parse_args()
    reader = Reader()
    for i, path in enumerate(args.videos, 1):
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            a = reader.analyze(path)
            output = dict(toma=i, confirmado=a["confirmed"], resultado=a["reason"])
        except ValueError as e:
            output = dict(toma=i, confirmado=False, resultado=str(e))
        print(json.dumps(dict(investigacion=True, **output), ensure_ascii=False))
