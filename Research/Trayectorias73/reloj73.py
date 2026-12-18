"""Estudio retrospectivo del tiempo a cobertura fija. No cambia aceptación ni emisión."""

import sys
from collections import defaultdict

import numpy as np
import torch
from capas66 import save
from evaluar61 import score
from paquete71 import sensors

from banco73 import HERE, ROOT, TEST
from evaluar_b73 import BANKS, NEW
from inferir73 import load, predict
from politica_b73 import verify
from preparar73 import meta
from relectura73 import read


def records(group, models):
    folder = BANKS[group][0]
    for name in TEST:
        data = read(meta(group, name))["rows"]
        batch = []
        cases = []
        for j, r in enumerate(data):
            o = r["old"]
            if not o:
                continue
            cases.append((r, o))
            if r["startFound"] is None or o["t90"] < 5.5:
                continue
            with np.load(
                folder / "puntos" / name / (str(r["seed"]) + ".npz"), allow_pickle=False
            ) as f:
                x = sensors(f["native"][:, 0], f["clean"][:, 0], f["vis"][:, 0])
                batch.append(x[j % 6])
        outputs = (
            iter(predict(models, np.stack(batch), stress=False)[:, 0])
            if batch
            else iter(())
        )
        for r, o in cases:
            orig = o["t90"]
            t = orig
            if r["startFound"] is not None and orig >= 5.5:
                pred = next(outputs)
                shift = r["startFound"] - o["onset"]
                # Combinar ambas estimaciones y volver al origen de la medición original.
                t = float(np.median(pred[:, 1:3])) + shift
                if not 0 < t <= 10:
                    t = orig
            fused = orig + float(np.clip((t - orig) / 2, -0.5, 0.5))
            ok = score(r, o)
            yield dict(
                seed=r["seed"],
                key=r["key"],
                old=orig,
                net=t,
                half=fused,
                T=r["T"],
                valid=ok["valid"],
            )
        assert next(outputs, None) is None


def stats(rows):
    data = [r for r in rows if r["valid"]]
    ans = dict(
        valid=len(data),
        keptFP=len(rows) - len(data),
        changed=sum(r["half"] != r["old"] for r in data),
    )
    for field in ("old", "net", "half"):
        e = np.array([abs(r[field] - r["T"]) for r in data])
        by = defaultdict(lambda: np.zeros(3))
        for r, v in zip(data, e, strict=True):
            w = abs(r["old"] - r["T"])
            by[r["seed"]] += [v - w, int(v < 0.5) - int(w < 0.5), 1]
        m = np.stack(list(by.values()))
        idx = np.random.default_rng(73501).integers(0, len(m), (5000, len(m)))
        delta, dhit, n = m[idx].sum(1).T
        ans[field] = dict(
            mae=float(e.mean()),
            hit=int(sum(e < 0.5)),
            p90=float(np.quantile(e, 0.9)),
            deltaCI=np.quantile(delta / n, [0.025, 0.975]).tolist(),
            hitChangeCI=np.quantile(dhit / n, [0.025, 0.975]).tolist(),
        )
    return ans


if __name__ == "__main__":
    verify()
    torch.set_num_threads(2)
    nets = load()
    out = {}
    for key, groups in (
        ("inicial", ["inicial"]),
        ("segunda", ["segunda"]),
        ("examen", ["examen"]),
        ("confirmacion", NEW),
    ):
        if key == "confirmacion" and "--previa" in sys.argv:
            break
        rows = [r for g in groups for r in records(g, nets)]
        out[key] = stats(rows)
        print(key, out[key], flush=True)
    save((ROOT if "--previa" in sys.argv else HERE) / "Reloj.json", out)
