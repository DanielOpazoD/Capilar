"""Lector retrospectivo T90 de investigación. Sin etiquetas simuladas en la interfaz."""

from pathlib import Path
import argparse, json
import numpy as np, torch
from bancos162 import ROOT, read, policy154, policy148
from lector160 import verify as previous, label as reason160
from lector142 import optical, review, message
from local142 import registered
from lector148 import screen, reason
from confirmar153 import uncertain, decide
from confirmar159 import inputs, decide as oldgate
from inferir140 import infer as older
from inferir146 import infer as light
from inferir152 import infer as vote152
from inferir157 import infer as vote157
from inferir164 import infer
from reloj159 import motion
from reloj153 import features, times
from reloj141 import subset
from evidencia165 import decision, signals
from reloj165 import finish
from anatomia163 import inspect
from sello166 import check


def verify():
    check()
    previous()
    from bancos162 import sha

    for k, v in read(ROOT / "r165/Dependencias.json").items():
        if sha(ROOT.parent / "Ciclos156" / k) != v:
            raise ValueError("Dependencia histórica distinta")


def last_policy():
    return read(ROOT.parent / "Ciclos156/r159/Politica.json")


def label(accepted, brain, past, frozen, base, f, i, margin, veto):
    if i is None:
        return "Sin seguimiento"
    if brain[i] and not accepted[i]:
        return "Anatomía no corroborada"
    if past[i] and veto[i]:
        return "Contradicción con la evidencia posterior"
    if accepted[i] and not past[i]:
        return "Corroboración retrospectiva"
    return reason160(past, frozen, base, f, i, margin)


def date(mask, starts, d, h, z, o, n, obs, r, policy):
    c = np.zeros(len(mask))
    ix = np.flatnonzero(mask)
    if len(ix):
        args = features(*[subset(v, ix) for v in (d, h, z, o, n)])
        old = policy154()["clock"]
        c[ix] = times(args, old["models"])[old["name"]]
    return finish(mask, starts, c, obs, r, policy["clock"])


class Reader:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r165/Politica.json")

    def analyze(self, path, direct=False):
        path = Path(path)

        def reject(why):
            return dict(event=None, confirmed=False, reason=why)

        raw, start = registered(path)
        if raw is None:
            return reject("Sin seguimiento o duración insuficiente")
        geom = inspect(path)
        if not geom or not geom["accepted"]:
            return reject("Anatomía no corroborada")
        x = optical(raw[None])
        x[:, :, :172] = 0
        base, m, f, o = screen(x, policy148())
        if not f["persistent"][0]:
            return reject(reason(f, 0, m))
        starts, d, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return reject("Registro no reproducible")
        prior = d["previous"]
        risk, conflict = uncertain(x, f["persistent"])
        n = vote152(x, False, False)
        frozen, margin = decide(n, m, f, risk, prior, policy154()["gate"], conflict)
        q = vote157(x, False, False)
        old = inputs(n, q, f, m, risk, prior)
        past, margin = oldgate(frozen, margin, old, last_policy()["gate"])
        obs = signals(past, prior, f, m, old, q, motion(x))
        r = infer(x)
        mask, w = decision(obs, r, self.policy["gate"])
        if not mask[0]:
            return reject(
                label(mask, mask, past, frozen, base, f, 0, margin, w["veto"])
            )
        events, clocks = date(
            mask,
            starts,
            d,
            older(x, True, False),
            light(x, True, False),
            o,
            vote152(x, True, False),
            obs,
            r,
            self.policy,
        )
        if direct:
            events[0]["t90"] = clocks[0]["withoutRestore"]
        return dict(event=events[0], confirmed=True, reason=message(events[0]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 166 · investigación")
    p.add_argument(
        "--directo",
        action="store_true",
        help="Excluir la rama de restauración 164 del reloj para captura directa",
    )
    p.add_argument("videos", nargs="+", type=Path)
    args = p.parse_args()
    reader = Reader()
    for i, path in enumerate(args.videos, 1):
        try:
            if not path.is_file():
                raise ValueError("Archivo ausente")
            result = reader.analyze(path, args.directo)["reason"]
        except ValueError as e:
            result = str(e)
        print(
            json.dumps(
                dict(toma=i, investigacion=True, resultado=result), ensure_ascii=False
            )
        )
