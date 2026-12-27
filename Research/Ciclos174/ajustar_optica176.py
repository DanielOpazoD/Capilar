"""Ajuste de la observación agregada con perfiles exclusivamente de entrenamiento."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch
from torch import nn

from fisica176 import optics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("banco", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if (
        sha256(args.banco.read_bytes()).hexdigest()
        != "78a61e508d0b31c83f478db114901e01b7cbdd30ca0be5d20869eec9150a163c"
    ):
        raise ValueError("Banco de desarrollo distinto del ciclo 170")
    torch.set_num_threads(1)
    with np.load(args.banco, allow_pickle=False) as f:
        x = optics(f["entrena_x"])
        target = f["entrena_label"][:, 6:44]
    assert len(x) == 6968
    features = x.reshape(-1, x.shape[2])
    params = {
        "center": features.mean(0, dtype="d").astype("f"),
        "scale": features.std(0, dtype="d").astype("f").clip(0.005),
    }
    data = torch.tensor(((x - params["center"]) / params["scale"]).clip(-8, 8))
    truth = torch.tensor(target)
    for k in range(3):
        torch.manual_seed(17601 + k)
        net = nn.Sequential(
            nn.Linear(data.shape[-1], 96),
            nn.SiLU(),
            nn.Linear(96, 64),
            nn.SiLU(),
            nn.Linear(64, 32),
            nn.SiLU(),
            nn.Linear(32, 2),
        )
        opt = torch.optim.AdamW(net.parameters(), lr=0.002)
        steps = 5200
        schedule = torch.optim.lr_scheduler.OneCycleLR(
            opt, max_lr=0.002, total_steps=steps, pct_start=0.08
        )
        for i in range(steps):
            idx = torch.randint(len(x), (384,))
            j = torch.randint(38, idx.shape)
            pred, log_s = net(data[idx, j]).unbind(-1)
            err = pred - truth[idx, j]
            # Ajuste robusto de centro y escala. La escala se usa para detectar observaciones imprecisas.
            log_s = log_s.clamp(-5, 0)
            loss = (err.abs() + 0.12 * (log_s + err.abs() * torch.exp(-log_s))).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 2)
            opt.step()
            schedule.step()
            if (i + 1) % 1000 == 0:
                print(k, i + 1, err.abs().mean().item(), flush=True)
        for j, layer in enumerate(net[::2]):
            params[f"w{k}_{j}"] = layer.weight.detach().numpy().T.copy()
            params[f"b{k}_{j}"] = layer.bias.detach().numpy()
    with args.output.open("xb") as f:
        np.savez_compressed(f, **params)


if __name__ == "__main__":
    main()
