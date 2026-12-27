"""Escenarios nuevos y repetición de archivos históricos sin revelar las etiquetas a la red."""

import json
import sys

import banco69
import inferir69
import inferir70
import lotes70
import numpy as np
import torch
from capas66 import save, sha
from confirmar69 import proposal
from decision69 import checked as rule69
from politica70 import checked as rule70
from politica70 import decide as extend70

import inferir71
from banco71 import ROOT, SETS, TEST
from historico71 import LEGACY, cache, eligible
from paquete71 import labels, sensors


def read(path):
    return json.loads(path.read_text())


def archive(name):
    return ROOT / (name + "-red.json")


def historical(name):
    return name.startswith("prev-")


def previous(p, prior, c69, c70):
    return prior or proposal(p["reference"], c69)[0] or extend70(p["reference"], p["signal"], c70)[0]


def replay(name, models):
    old = name[5:]
    out = {}
    with np.load(cache(old), allow_pickle=False) as f:
        x = f["x"]
        for i in range(0, len(x), 48):
            pred = inferir71.predict(models, x[i : i + 48])
            for key, new in zip(f["keys"][i : i + 48], pred, strict=True):
                assert key not in out
                out[str(key)] = new
    save(archive(name), out)
    print(name, len(out), flush=True)


def load_observations(name, ids):
    batch = []
    for seed in ids:
        with np.load(ROOT / "puntos" / name / f"{seed}.npz", allow_pickle=False) as data:
            batch.append({k: v[:, 0] for k, v in data.items()})
    x = {k: np.concatenate([r[k] for r in batch]) for k in batch[0]}
    values = sensors(x.pop("native"), x["clean"], x["vis"])
    return values, x


def run(name, models, nets69, nets70):
    index = read(ROOT / "puntos" / name / "index.json")
    assert index["tests"] == ["nuevo"] and index["code"] == sha(banco69.HERE / "reposo69.py")
    ids = SETS[name]
    rows = []
    for j in range(0, len(ids), 8):
        x, obs = load_observations(name, ids[j : j + 8])
        pred = inferir71.predict(models, x)
        old = inferir69.predict(nets69, obs)
        past = inferir70.predict(nets70, obs)
        for a, b, c in zip(pred, old, past, strict=True):
            rec = index["rows"][len(rows)]
            if rec["nuevo"] != "ok":
                a = b = c = None
            else:
                b.update({k: rec[k] for k in ("start", "stable", "delta", "support")})
            rows.append(dict(key=rec["key"], state=rec["nuevo"], reference=b, signal=c, trial=a))
    assert len(rows) == len(index["rows"]) == 6 * len(ids)
    save(archive(name), rows)
    print(name, len(rows), flush=True)


def table(name, *, with_truth=False):
    c69, c70 = rule69(), rule70()
    preds = read(archive(name))
    if historical(name):
        for r, prior, p in lotes70.table(name[5:]):
            v, s = p["reference"], p["signal"]
            t = preds.get(r["key"])
            assert t or not eligible(v, s)
            yield r, previous(p, prior, c69, c70), dict(p, trial=t), None
    else:
        rows = read(ROOT / (name + ".json"))
        base = (
            read(ROOT / (name + "-previo.json"))
            if name in TEST
            else [dict(key=r["key"], event=None) for r in rows]
        )
        y = labels(name) if with_truth else None
        for i, (r, p, b) in enumerate(zip(rows, preds, base, strict=True)):
            assert r["key"] == p["key"] == b["key"]
            truth = None
            if y is not None and p["trial"]:
                assert y["label"][i, 0]
                target = y["truth"][i]
                truth = dict(
                    d=float(target[-3:, 13].mean()),
                    g=float(target[-3:, 27].mean()),
                    m=float(target[:, 13].min()),
                    t=None if r["T"] is None else r["T"] + r["start"] - p["reference"]["start"],
                    green=target[:, 27].tolist(),
                    sequence=target[:, 13].tolist(),
                )
            yield r, previous(p, b["event"], c69, c70), p, truth


if __name__ == "__main__":
    torch.set_num_threads(3)
    nets = inferir71.load()
    old = inferir69.load()
    prior = inferir70.load()
    for name in sys.argv[1:]:
        if name in TEST or name.removeprefix("prev-") in LEGACY:
            from politica71 import checked

            checked()
        if archive(name).exists():
            continue
        if historical(name):
            replay(name, nets)
        else:
            run(name, nets, old, prior)
