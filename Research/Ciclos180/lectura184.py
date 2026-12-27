"""Capilar 184, una toma retrospectiva. Las referencias de evaluación no entran al lector."""

from pathlib import Path
import numpy as np
from datos180 import ROOT, read, baseline, views
from inferir183 import infer, add
from reloj180 import predict
from evidencia182 import risks
from reloj178 import summary


def branches(a, options):
    n = a["support"][:, 1]
    p, _, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, spread, u, r, df, ss, gap, sm = a["optical"].T
    # Segunda perspectiva del tejido. Reponderar nodos no crea una observación independiente.
    _, _, cm, _, confidence = summary(a["clean"])
    pc = 1 - a["clean"][:, -1]
    stable = (abs(cm - a["when"]) < 0.4) & (confidence > 0.55) & (pc > 0.78)
    corroborated = (n > 0.98) & (hf > 0.60) & (hm > 0.55) & stable
    extra = (~a["take"]) & corroborated
    out = dict(only178=a["take"], rescue=extra)
    if options is None:
        return out
    cross, acc, tail = risks(a, options)
    physical = (hf > 0.55) & (hm > 0.55) & (abs(cm - a["when"]) < 0.5)
    prob = 1 - a["gpu"][:, -1]
    high = (prob > 0.85) & (p > 0.80) & (ss > 0) & physical
    out.update(cross=cross, acc=acc, tail=tail, high=high, prob=prob)
    return out


def expansion(b, cut):
    return (
        b["high"]
        & (b["cross"] > cut["cross"])
        & (b["acc"] > cut["accuracy"])
        & (b["tail"] > cut["tail"])
    )


def classify(a, policy):
    b = branches(a, policy["evidence"])
    base = a["take"]
    more = b["rescue"]
    extended = expansion(b, policy["cut"])
    current = base | more | extended
    date, w = predict(a, policy["clock"])
    old = predict(a, policy["clock180"])[0]
    clean = predict(a, policy["clock181"])[0]
    # La mediana comparativa conserva la misma admisión que el 178.
    choices = {
        "178": (base, a["t178"]),
        "mediana": (base, a["when"]),
        "180": (base, old),
        "181": (base, clean),
        "182": (base | more, clean),
        "184": (current, date),
    }
    return choices, b, w


def emit(a, policy, geometry, starts):
    choices, b, w = classify(a, policy)
    out = []
    for i, start in enumerate(starts):
        item = {}
        for k, (admit, date) in choices.items():
            item[k] = (
                dict(t90=float(date[i]), at=float(start) + 9.9, onset=float(start))
                if geometry[i] and admit[i]
                else None
            )
        item["route"] = (
            "geometría"
            if not geometry[i]
            else "anterior"
            if item["178"]
            else "óptica"
            if item["182"]
            else "red"
            if item["184"]
            else "sin respaldo"
        )
        item["mass"] = float(b["prob"][i])
        item["weights"] = w[i].tolist()
        out.append(item)
    return out


def analyze(path):
    import torch
    from sello184 import verify
    from lector172 import verify as older
    from lector142 import review, optical
    from local142 import registered
    from anatomia163 import inspect
    from lector154 import Reader
    from atlas181 import detail
    from mascara181 import clean
    from inferencia174 import infer as previous, neural
    import fisica176

    verify()
    older()
    torch.set_num_threads(1)

    def decline(reason):
        return dict.fromkeys(["178", "mediana", "180", "181", "182", "184"]) | dict(
            route=reason
        )

    raw, start = registered(path)
    if raw is None:
        return decline("sin seguimiento")
    geom = inspect(path)
    if not geom or not geom["accepted"]:
        return decline("geometría")
    starts, old, repeated = review(path)
    if not np.array_equal(raw, repeated) or abs(start - starts[0]) > 1e-6:
        return decline("no reproducible")
    h = np.where(old["previous"], old["previousDate"], 0.0)
    strict = Reader().analyze(path)["event"]
    g = np.array([strict["t90"] if strict else 0.0])
    x = optical(raw[None])
    x[:, :, :178] = 0
    a = baseline(h, g, previous(x))
    z = clean(raw[None])
    a["clean"] = 0.5 * (neural(z)["n"][:, -1] + fisica176.infer(z)[:, -1])
    dense = detail(raw[None])
    a["signal"] = views(dense)
    add(a, infer(dense))
    return emit(a, read(ROOT / "Politica.json"), [True], starts)[0]


if __name__ == "__main__":
    import argparse, json

    p = argparse.ArgumentParser(description="Solo investigación en videos locales")
    p.add_argument("archivo", type=Path)
    p.add_argument("--diagnostico", action="store_true")
    args = p.parse_args()
    r = analyze(args.archivo)
    value = r["184"]
    print(
        "Investigación ·",
        (
            "Sin cifra"
            if not value
            else "≥8 s"
            if value["t90"] >= 8
            else f"{value['t90']:.2f} s"
        ),
    )
    if args.diagnostico:
        print(json.dumps(r, allow_nan=False, ensure_ascii=False))
