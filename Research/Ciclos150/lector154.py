"""Lector experimental de un archivo. Conservar la abstención como resultado."""

import argparse, json
from pathlib import Path
import numpy as np, torch
from bancos150 import ROOT, policy148, read
from local142 import registered
from lector142 import optical, review, message
from lector148 import screen, reason
from inferir140 import infer as infer140
from inferir146 import infer as infer146
from inferir152 import infer
from confirmar153 import uncertain, decide, evidence
from reloj153 import finish
from sello154 import check


def verify():
    from sello148 import check as previous
    from sello142 import check as older
    from sellar83 import verify as verify83

    check()
    previous()
    from bancos150 import previous as bank, sha

    for k, digest in read(ROOT / "r153/Dependencias.json").items():
        if sha(bank.ROOT / k) != digest:
            raise ValueError("Dependencia alterada")
    older()
    verify83()


def label(a, base, f, i, m):
    if i is None:
        return "Sin seguimiento"
    if base[i] and not a[i]:
        return "Contradicción tras retirar deriva sin confirmación de 136"
    if a[i] and not base[i]:
        return "Recuperación corroborada por contraste diferencial"
    return reason(f, i, m)


class Reader:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r153/Politica.json")
        self.previous = policy148()

    def analyze(self, path):
        path = Path(path)
        raw, start = registered(path)

        def reject(why):
            return dict(event=None, confirmed=False, reason=why)

        if raw is None:
            return reject("Sin seguimiento o duración insuficiente")
        x = optical(raw[None])
        x[:, :, :172] = 0
        a, m, f, o = screen(x, self.previous)
        if not f["persistent"][0]:
            return reject(reason(f, 0, m))
        n = infer(x, False, False)
        if not a[0] and not evidence(n, m, f)[1][0]:
            return reject("Sin corroboración diferencial")
        risk, conflict = uncertain(x, f["persistent"])
        # Una fecha de otro reloj nunca entra en la decisión.
        starts, old, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return reject("Seguimiento no reproducible")
        sel, margin = decide(
            n, m, f, risk, old["previous"], self.policy["gate"], conflict
        )
        if not sel[0]:
            return reject(reason(f, 0, margin))
        h = infer140(x, True, False)
        z = infer146(x, True, False)
        events, _ = finish(
            sel, starts, old, h, z, o, infer(x, True, False), self.policy["clock"]
        )
        return dict(event=events[0], confirmed=True, reason=message(events[0]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Investigación · sin validación clínica"
    )
    parser.add_argument("videos", nargs="+", type=Path)
    reader = Reader()
    for i, p in enumerate(parser.parse_args().videos, 1):
        if not p.is_file():
            parser.error("Archivo ausente")
        print(
            json.dumps(
                dict(toma=i, investigacion=True, resultado=reader.analyze(p)["reason"]),
                ensure_ascii=False,
            )
        )
