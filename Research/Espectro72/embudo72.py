"""Auditoría posterior. Medir qué excluye el primer filtro sin cambiar el experimento cerrado."""

from collections import Counter

import torch
from capas66 import save
from historico71 import eligible
from politica70 import profile

from banco72 import HERE, ROOT, SETS, TEST
from evaluar72 import branches, diagnostics
from inferir72 import load, predict
from lotes72 import archive, baseline, fresh_inputs, read
from politica72 import checked, decide
from senales72 import describe


def first(v, s):
    if not v or not s:
        return "sin seguimiento"
    if v["interrupted"] or v["support"] < 10 or v["regions"] < 7:
        return "continuidad"
    if v["drop"] < 0.10 or v["stable"] > 3 or v["clip"] > 0.24:
        return "calidad óptica"
    a = profile(v, s)
    if a["snr"] <= 2.5:
        return "contraste frente al ruido"
    if min(a["old"], a["t"]) <= 5:
        return "reloj previo corto"
    if a["value"] <= -1:
        return "evidencia previa baja"
    return None


def infer(name, nets):
    out = []
    ids = SETS[name]
    for j in range(0, len(ids), 8):
        x, _ = fresh_inputs(name, ids[j : j + 8])
        out.extend(predict(nets, x))
    assert len(out) == 6 * len(ids)
    save(ROOT / ("todos-" + name + ".json"), out)


def audit():
    cfg = checked()
    torch.set_num_threads(2)
    nets = load()
    for name in TEST:
        if not (ROOT / ("todos-" + name + ".json")).exists():
            infer(name, nets)
    rows = []
    counts = Counter()
    bycontrol = Counter()
    for name in TEST:
        full = read(ROOT / ("todos-" + name + ".json"))
        observed = read(archive(name))
        for (r, b, p), h in zip(baseline(name), full, strict=True):
            v, s, q = p["reference"], p["signal"], p["trial"]
            if not v:
                h = None
            why = first(v, s)
            assert (why is None) == eligible(v, s) == (r["key"] in observed)
            e, reason = decide(v, s, q, observed.get(r["key"]), cfg)
            code = "previo" if b else "inicial · " + why if why else "72 · " + reason
            (counts if r["T"] else bycontrol)[code] += 1
            a = describe(v, s, q, h) if h else None
            rows.append(dict(r=r, a=a, h=h, start=v and v["start"], prior=bool(b), passed=not why))
    unreachable = [v for v in rows if not v["prior"] and not v["passed"]]
    save(
        HERE / "Embudo.json",
        dict(
            positive=dict(counts),
            control=dict(bycontrol),
            crossingsExcluded=sum(r["r"]["T"] is not None for r in unreachable),
            crossingsEligible=sum(
                r["r"]["T"] is not None and not r["prior"] and r["passed"] for r in rows
            ),
            all=branches(rows),
            abstentionsBeforeFilter=branches(unreachable),
            pairs=diagnostics(rows),
        ),
    )
    print(counts, bycontrol)


if __name__ == "__main__":
    audit()
