"""Examen del lector sellado. Las etiquetas se abren solo para puntuar."""

from pathlib import Path
import numpy as np
import torch
from datos174 import ROOT, W, read, write, profiles, tracked, AXIS
from inferencia174 import infer
from reloj178 import clocks
from lector178 import conclude
from decision177 import combine, action, wait
from metricas179 import analyze
from contrastes178 import benchmark, adversarial
from sello178 import verify


def demonstrate(rr, d, policy):
    # Selección reproducible para explorar curvas. La puntuación usa todos los casos.
    p = combine(d, policy["cal"])
    act = action(p)
    delta, ask = wait(act, policy["wait"])
    cases = []

    def show(i, name):
        r = rr[i]
        cases.append(
            dict(
                name=name,
                key=r["key"],
                T=r["T"],
                event=r["178"],
                old=r["172"],
                reason=r["reason"],
                dist=p[i].round(6).astype(float).tolist(),
                physical=(1 - d["f"][i, :, -1]).tolist(),
                net=(1 - d["n"][i, :, -1]).tolist(),
                gain=delta[i].tolist(),
                ask=ask[i].tolist(),
            )
        )

    for name, test in [
        (
            "Acierto nuevo",
            lambda r: (
                r["178"]
                and not r["172"]
                and r["T"]
                and abs(r["178"]["t90"] - r["T"]) < 0.5
            ),
        ),
        (
            "Error de fecha",
            lambda r: r["178"] and r["T"] and abs(r["178"]["t90"] - r["T"]) >= 0.5,
        ),
        ("Medición perdida", lambda r: not r["178"] and r["172"]),
        ("Falso positivo", lambda r: r["178"] and not r["T"]),
    ]:
        j = next((i for i, r in enumerate(rr) if test(r)), None)
        if j is not None:
            show(j, name)
    for i, r in enumerate(rr[:-1]):
        if (
            r["bank"] == "estres"
            and r["178"]
            and r["T"]
            and not rr[i + 1]["T"]
            and r["seed"] == rr[i + 1]["seed"]
            and rr[i + 1]["slot"] == r["slot"] + 1
        ):
            show(i, "Pareja · recuperación")
            show(i + 1, "Pareja · detención")
            break
    write(ROOT / "Ejemplos.json", cases)


def evaluate():
    verify()
    torch.set_num_threads(2)
    policy = read(ROOT / "Politica.json")
    path = ROOT / "Lecturas.json"
    if path.exists():
        raise FileExistsError(path)
    rows, x = profiles(179)
    rr = tracked(rows)
    h, g = clocks(rr)
    active = [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    starts = [r["onset"] for r in rr]
    d = infer(x)
    np.savez(W / "examen179.npz", **d)
    for name in ["f", "n", "old"]:
        np.testing.assert_allclose(d[name].sum(-1), 1, atol=2e-6)
    out = iter(conclude(h, g, d, active, starts, policy))
    records = []
    for r in rows:
        z = (
            next(out)
            if r["idx"] is not None
            else dict(event=None, reason="sin seguimiento")
        )
        item = {
            k: r[k]
            for k in ("key", "seed", "slot", "bank", "T", "start", "onset", "idx")
        }
        item.update(
            {
                "136": r["last"],
                "154": r["prior154"],
                "166": r["prior166"],
                "172": r["event"],
                "178": z.pop("event"),
            }
        )
        records.append(dict(**item, **z))
    assert next(out, None) is None
    write(path, records)
    z = analyze(records)
    write(ROOT / "Resultado.json", z)
    print(z["banks"]["total"], z["checks"], flush=True)
    demonstrate(tracked(records), d, policy)
    evidence = benchmark(x, rr, d, policy)
    j = np.array([i for i, r in enumerate(rr) if r["bank"] == "estres"])
    evidence["stress"] = benchmark(
        x[j], [rr[i] for i in j], {k: v[j] for k, v in d.items()}, policy
    )
    # Mismas 192 primeras secuencias rastreables del reto, incluidos los controles.
    evidence["altered"] = [
        adversarial(x[j[:192]], policy, origin=k) for k in [13, 21, 29]
    ]
    write(ROOT / "Contrastes.json", evidence)
    verify()


if __name__ == "__main__":
    evaluate()
