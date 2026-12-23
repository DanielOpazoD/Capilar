"""Ajuste exclusivamente por bloques de manos. Los pesos definitivos se eligen en calibración."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

from red345 import Net, loss, store
from tejido343 import HERE, B

RUNS = [(group, idx) for group in ("directo", "corregido") for idx in range(4)]


def train(task):
    group, idx = task
    torch.set_num_threads(1)
    seed = 34500 + idx
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    xkey = "x" if group == "corregido" else "x0"

    def fetch(tag):
        with np.load(B / f"{tag}.npz", allow_pickle=False) as f:
            result = {
                k: torch.tensor(
                    f[k], dtype=torch.float32 if f[k].dtype.kind == "f" else torch.bool
                )
                for k in ("valid", "stop", "ideal", "truth", "deficit", xkey)
            }
        assert result["truth"].view(-1, 5)[:, :2].min() > 0
        assert result["stop"].view(-1, 5)[:, 2:4].all()
        return result

    tr, cal = fetch("ajuste"), fetch("cal")
    net = Net()
    net.normalize(tr[xkey][tr["valid"]])
    path = HERE / "pesos" / f"{group}{idx}.npz"
    optimizer = torch.optim.AdamW(net.parameters(), lr=0.0025, weight_decay=0.015)
    epochs = 65
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, epochs, eta_min=0.00018
    )
    best = float("inf")
    log = []
    for epoch in range(1, epochs + 1):
        net.train()
        for ids in torch.randperm(len(tr["valid"]) // 5).split(24):
            ix = (5 * ids[:, None] + torch.arange(5)).flatten()
            a = {k: x[ix] for k, x in tr.items()}
            optimizer.zero_grad(set_to_none=True)
            r = loss(net(a[xkey]), a)
            r.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            optimizer.step()
        schedule.step()
        if epoch % 5 == 0:
            net.eval()
            with torch.inference_mode():
                pred = net(cal[xkey])
                metric = float(loss(pred, cal))
                valid = (cal["truth"] > 0) & cal["valid"]
                mae = float((pred["clock"] - cal["truth"])[valid].abs().mean())
            log.append([epoch, round(metric, 6), round(mae, 6)])
            if metric < best:
                best = metric
                chosen = epoch
                store(path, net)
    return {"group": group, "seed": seed, "selected": chosen, "history": log}


if __name__ == "__main__":
    (HERE / "pesos").mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        results = []
        for rec in pool.map(train, RUNS):
            results.append(rec)
            print(rec["group"], rec["seed"], rec["selected"], flush=True)
    (HERE / "Entrenamiento345.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
