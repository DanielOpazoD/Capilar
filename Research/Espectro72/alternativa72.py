"""Diagnóstico exploratorio de la compuerta inicial. Nunca cambia las decisiones oficiales."""

from collections import Counter

import numpy as np
import torch
from capas66 import save
from evaluar61 import score
from lotes71 import previous, rule69, rule70
from paquete71 import sensors
from politica70 import profile
from politica71 import checked as oldcheck
from politica71 import decide as olddecide

from banco72 import HERE, ROOT, TEST
from diagnostico72 import first
from inferir72 import load, predict
from lotes72 import read
from politica72 import checked, clock, evidence, screen
from politica_b72 import certify, verify
from robustez72 import compute
from senales72 import describe


def proposed(v, s):
    if first(v, s) != "contraste frente al ruido":
        return None
    w = s["sample"]
    firsts = np.asarray(w["first"])
    factors = np.minimum(firsts, firsts - w["end"]) / np.maximum(0.5, w["noise"])
    alt = float(np.median(factors[1:]))
    p = profile(v, s)
    if alt <= 2.5 or p["value"] <= -1 or min(p["old"], p["t"]) <= 5:
        return None
    return alt


def test(directory, nets):
    c69, c70, c71, cfg = rule69(), rule70(), oldcheck(), checked()
    candidates = []
    for name in TEST:
        labels = read(directory / (name + ".json"))
        archive = read(directory / (name + "-lectores.json"))
        last = None
        for i, (p, r) in enumerate(zip(archive, labels, strict=True)):
            assert r["key"] == p["key"]
            v, s = p["reference"], p["signal"]
            alt = proposed(v, s)
            if alt is None:
                continue
            if last != r["seed"]:
                last = r["seed"]
                with np.load(directory / "puntos" / name / f"{last}.npz", allow_pickle=False) as data:
                    batch = sensors(data["native"][:, 0], data["clean"][:, 0], data["vis"][:, 0])
            candidates.append((name, i, r, p, alt, batch[i % 6]))
    counts = Counter()
    preds = []
    for i in range(0, len(candidates), 48):
        preds.extend(predict(nets, np.stack([a[-1] for a in candidates[i : i + 48]])))
    import time

    for name in TEST:
        while not (directory / (name + "-previo.json")).exists():
            time.sleep(3)
    baseline = {name: read(directory / (name + "-previo.json")) for name in TEST}
    issued = []
    for (name, i, r, p, alt, x), h in zip(candidates, preds, strict=True):
        prior = baseline[name][i]
        assert prior["key"] == r["key"]
        v, s, q = p["reference"], p["signal"], p["trial"]
        before = previous(p, prior["event"], c69, c70) or olddecide(v, s, q, c71)[0]
        group = "cruce" if r["T"] is not None else "control"
        counts["admitidos " + group] += 1
        if before:
            counts["ya medidos"] += 1
            continue
        a = describe(v, s, q, h)
        a["snr"] = alt
        reason = screen(a)
        if reason or evidence(a) < cfg["threshold"]:
            counts[reason or "margen"] += 1
            continue
        result = compute(nets, [(r["key"], x)])[r["key"]]
        veto = certify(a, result)
        if veto:
            counts[veto] += 1
            continue
        event = dict(t90=clock(a), at=v["start"] + 9.90)
        measured = score(r, event)
        counts["propuesta " + group] += 1
        issued.append(dict(key=r["key"], **measured))
    return dict(counts=counts, issued=issued)


if __name__ == "__main__":
    verify()
    torch.set_num_threads(2)
    nets = load()
    data = {}
    for k, path in (("first", ROOT), ("independent", ROOT / "confirmacion")):
        data[k] = test(path, nets)
        print(k, data[k], flush=True)
    save(HERE / "Alternativa.json", data)
