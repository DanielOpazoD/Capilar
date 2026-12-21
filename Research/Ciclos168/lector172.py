"""Lector experimental de video del pulpejo. Entrada local sin etiquetas."""

from pathlib import Path
import json, argparse
import numpy as np
import torch
from bancos168 import ROOT, read, policy148, policy154
from lector166 import verify as previous
from lector142 import optical, review, message
from local142 import registered
from lector148 import screen
from confirmar153 import uncertain, decide
from confirmar159 import inputs
from inferir140 import infer as older
from inferir146 import infer as light
from inferir152 import infer as vote152
from inferir157 import infer as vote157
from inferir164 import infer as vote164
from inferir170 import infer
from reloj159 import motion
from reloj153 import features, times
from reloj141 import subset
from evidencia165 import signals
from anatomia163 import inspect
from confiar169 import screen as review_gate
from reloj171 import evaluate
from sello172 import check


def verify():
    previous()
    check()


def initial(old, f, m, x, q, design, strict, r164, r170, policy, direct):
    # Las admisiones históricas del 160 y 166 no son entradas.
    d = signals(strict, old["previous"], f, m, design, q, motion(x))
    d["strict"] = strict
    accept, u = review_gate(d, r164, r170, policy, direct)
    return accept, u, d


def finalize(starts, old, h, z, o, proj, first, u, d, geom, r, policy, direct):
    active = np.array([g is not None and g["accepted"] for g in geom], bool)
    idx = np.flatnonzero(first & active)
    records = [None] * len(first)
    event = records.copy()
    if len(idx):
        a = features(*[subset(v, idx) for v in (old, h, z, o, proj)])
        base = policy154()["clock"]
        c = times(a, base["models"])[base["name"]]
        y, veto, details = evaluate(
            c,
            old["previousDate"][idx],
            subset(d, idx),
            subset(u, idx),
            subset(r, idx),
            policy["clock"],
            direct,
        )
        for j, i in enumerate(idx):
            records[i] = {k: float(v[j]) for k, v in details.items()}
            records[i]["falseEnd"] = bool(veto[j])
            if not veto[j]:
                event[i] = dict(
                    t90=float(y[j]), onset=float(starts[i]), at=float(starts[i]) + 9.9
                )
    return event, records


def diagnostic(i, d, u, first, geom, records):
    return dict(
        persistent=bool(d["persistent"][i]),
        strict=bool(d["strict"][i]),
        previous=bool(d["previous"][i]),
        eligible=bool(u["eligible"][i]),
        margin=float(u["margin"][i]),
        domain=float(u["domain"][i]),
        veto=bool(u["veto"][i]),
        beforeAnatomy=bool(first[i]),
        anatomy=geom[i],
        terminal=u["terminal"][i].tolist(),
        cross=u["p"][i].tolist(),
        clocks=records[i],
    )


def explain(z):
    if not z:
        return "Sin seguimiento o duración insuficiente"
    if not z["persistent"]:
        return "Sin señal persistente de cruce"
    if z["veto"]:
        return "La trayectoria contradice el cruce"
    if not z["beforeAnatomy"]:
        return "Evidencia insuficiente frente a controles"
    if not z["anatomy"] or not z["anatomy"]["accepted"]:
        return "Anatomía no corroborada"
    if z["clocks"]["falseEnd"]:
        return "Fecha prematura según la trayectoria posterior"
    return (
        "Cruce confirmado por la ruta 154"
        if z["strict"]
        else "Cruce corroborado por el nuevo modelo"
    )


class Reader:
    def __init__(self):
        verify()
        torch.set_num_threads(1)
        self.policy = read(ROOT / "r171/Politica.json")

    def analyze(self, path, direct=False):
        path = Path(path)

        def reject(why):
            return dict(event=None, confirmed=False, reason=why)

        raw, start = registered(path)
        if raw is None:
            return reject(explain(None))
        x = optical(raw[None])
        x[:, :, :172] = 0
        _, m, f, o = screen(x, policy148())
        if not f["persistent"][0]:
            return reject("Sin señal persistente de cruce")
        geom = [inspect(path)]
        if not geom[0] or not geom[0]["accepted"]:
            return reject("Anatomía no corroborada")
        starts, old, repeated = review(path)
        if not np.array_equal(raw, repeated) or abs(starts[0] - start) > 1e-6:
            return reject("Registro no reproducible")
        prior = old["previous"]
        risk, conflict = uncertain(x, f["persistent"])
        n = vote152(x, False, False)
        strict, _ = decide(n, m, f, risk, prior, policy154()["gate"], conflict)
        q = vote157(x, False, False)
        design = inputs(n, q, f, m, risk, prior)
        r = infer(x)
        first, u, d = initial(
            old, f, m, x, q, design, strict, vote164(x), r, self.policy, direct
        )
        if first[0]:
            events, records = finalize(
                starts,
                old,
                older(x, True, False),
                light(x, True, False),
                o,
                vote152(x, True, False),
                first,
                u,
                d,
                geom,
                r,
                self.policy,
                direct,
            )
        else:
            events = records = [None]
        diag = diagnostic(0, d, u, first, geom, records)
        return dict(
            event=events[0],
            confirmed=bool(events[0]),
            diagnostic=diag,
            reason=message(events[0]) if events[0] else explain(diag),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 172 · investigación")
    p.add_argument(
        "--directo",
        action="store_true",
        help="Usar calibración para RGB previo a H.264",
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
