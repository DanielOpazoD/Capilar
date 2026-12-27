"""Entrenamiento determinista en CPU. Un lote contiene únicamente manos completas."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import torch
from red345 import Net, store

from banco348 import HERE, B, records
from perfil350 import channels
from red350 import GROUPS, SEEDS, loss


def batch(tag, name):
    assert tag in ("ajuste", "cal")
    with np.load(B / (tag + ".npz"), allow_pickle=False) as data:
        z = {
            k: torch.tensor(
                data[k], dtype=torch.bool if k == "valid" else torch.float32
            )
            for k in ("truth", "valid", "target")
        }
        if name == "lineal":
            from lineal350 import corpus
            from perfiles349 import ready

            ready(tag, B / ("lineal_" + tag + ".npz"))
            z["x"] = torch.tensor(corpus(tag), dtype=torch.float32)
        else:
            z["x"] = torch.tensor(channels(data, name), dtype=torch.float32)
    # Evitar objetivos incompatibles en clips H.264 idénticos al entrenar.
    # Conservar los siete índices para no desordenar contrastes por mano.
    if tag == "ajuste":
        clips = records(tag)
        counts = Counter(r["sha"] for r in clips)
        z["valid"] &= torch.tensor([counts[r["sha"]] == 1 for r in clips])
    t = z["truth"].view(-1, 7)
    assert (t[:, :4] > 0).all() and (t[:, 4:] < 0).all()
    assert (t[:, 0] == t[:, 1]).all() and (t[:, 2] == t[:, 3]).all()
    return z


def train(name, seed, epochs=50):
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    x, v = batch("ajuste", name), batch("cal", name)
    model = Net()
    model.normalize(x["x"][x["valid"]])
    optim = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.012)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optim, epochs, eta_min=0.0002)
    best = float("inf")
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        for ids in torch.randperm(len(x["valid"]) // 7).split(24):
            ix = (7 * ids[:, None] + torch.arange(7)).flatten()
            a = {k: d[ix] for k, d in x.items()}
            optim.zero_grad(set_to_none=True)
            cost = loss(model(a["x"]), a, name in (*GROUPS[2:], "lineal"))
            cost.backward()
            torch.nn.utils.clip_grad_norm_(
                model.parameters(), 1.0, error_if_nonfinite=True
            )
            optim.step()
        schedule.step()
        if epoch % 5 == 0:
            model.eval()
            with torch.inference_mode():
                pred = model(v["x"])
                valid = v["valid"] & (v["truth"] > 0)
                mae = float(abs(pred["clock"] - v["truth"])[valid].mean())
                # Mismo criterio de selección para todas las representaciones.
                metric = float(loss(pred, v, True))
                history.append([epoch, round(metric, 6), round(mae, 6)])
                if metric < best:
                    chosen = epoch
                    best = metric
                    store(HERE / "pesos" / f"{name}{seed}.npz", model)
    return {"group": name, "seed": seed, "epoch": chosen, "history": history}


if __name__ == "__main__":
    (HERE / "pesos").mkdir(exist_ok=True)
    output = []
    with ProcessPoolExecutor(4) as pool:
        for f in as_completed(
            [pool.submit(train, g, s) for s in SEEDS for g in (*GROUPS, "lineal")]
        ):
            row = f.result()
            output.append(row)
            print(row["group"], row["seed"], row["epoch"], flush=True)
    data = sorted(output, key=lambda r: (r["group"], r["seed"]))
    (HERE / "Entrenamiento350.json").write_text(json.dumps(data, indent=2) + "\n")
