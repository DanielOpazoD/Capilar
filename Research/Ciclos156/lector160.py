"""Lectura local de investigación, con abstención y marcador de 8 a 10 s."""

from pathlib import Path
import argparse, json
import torch, numpy as np
from lector154 import verify as verify154
from bancos156 import ROOT, read, sha, policy154, policy148
from lector142 import optical, review, message
from lector148 import screen, reason
from local142 import registered
from confirmar153 import uncertain, decide, evidence
from inferir140 import infer as older
from inferir146 import infer as light
from inferir152 import infer as vote152
from inferir157 import infer
from confirmar159 import inputs, decide as gate
from reloj159 import motion, finish
from sello160 import check


def verify():
    check()
    verify154()
    for k, v in read(ROOT / "r159/Dependencias.json").items():
        if sha(ROOT.parent / "Ciclos150" / k) != v:
            raise ValueError("Cambió el comparador")


def label(sel, frozen, base, f, i, margin):
    from lector154 import label as describe

    if i is not None and sel[i] and not frozen[i]:
        return "Nueva corroboración sin restaurar color"
    return describe(frozen, base, f, i, margin)


class Reader:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r159/Politica.json")
        self.old = policy154()

    def analyze(self, path):
        path = Path(path)

        def reject(why):
            return dict(event=None, confirmed=False, reason=why)

        raw, start = registered(path)
        if raw is None:
            return reject("Sin seguimiento o duración insuficiente")
        x = optical(raw[None])
        x[:, :, :172] = 0
        base, m, f, o = screen(x, policy148())
        if not f["persistent"][0]:
            return reject(reason(f, 0, m))
        n = vote152(x, False, False)
        if not base[0] and not evidence(n, m, f)[1][0]:
            return reject("Falta de corroboración óptica")
        risk, conflict = uncertain(x, f["persistent"])
        starts, d, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return reject("Registro no reproducible")
        a, margin = decide(n, m, f, risk, d["previous"], self.old["gate"], conflict)
        q = infer(x, False, False)
        design = inputs(n, q, f, m, risk, d["previous"])
        sel, margin = gate(a, margin, design, self.policy["gate"])
        if not sel[0]:
            return reject(label(sel, a, base, f, 0, margin))
        events, _ = finish(
            sel,
            starts,
            d,
            older(x, True, False),
            light(x, True, False),
            o,
            vote152(x, True, False),
            q,
            motion(x),
            self.old["clock"],
            self.policy["clock"],
        )
        return dict(event=events[0], confirmed=True, reason=message(events[0]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capilar 160, solo investigación")
    parser.add_argument("videos", nargs="+", type=Path)
    reader = Reader()
    for i, p in enumerate(parser.parse_args().videos, 1):
        try:
            if not p.is_file():
                raise ValueError("Archivo ausente")
            result = reader.analyze(p)["reason"]
        except ValueError as e:
            result = str(e)
        print(
            json.dumps(
                dict(toma=i, investigacion=True, resultado=result), ensure_ascii=False
            )
        )
