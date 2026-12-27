"""Piloto retrospectivo de tiempo hasta el cruce, aislado del lector de producción."""

import csv
import json
from pathlib import Path

import banco660 as bank
import color660
import inferir661
import numpy as np
import torch
from torch import nn

WORK = Path(__file__).resolve().parents[2] / "build/ciclos666"
SPLITS = {
    "ajuste": ("g659", "h659"),
    "calibracion": ("e664", "f664"),
    "evaluacion": ("g665", "h665"),
}
INPUTS = ("cola", "perfil", "ideal", "multivariable")
N = 100
T = (np.arange(N) + 0.5) / 10


def reference(stage):
    if stage == "ajuste":
        return {}
    index = {}
    filename = (
        "Predicciones664.csv" if stage == "calibracion" else "Predicciones665.csv"
    )
    with (bank.WORK / filename).open() as f:
        for row in csv.DictReader(f):
            if row["origen"] == "general":
                k = (row["replica"] + row["condicion"], row["id"])
                if k in index:
                    raise ValueError("Exposición repetida")
                index[k] = float(row["663C"] or "nan")
    if len(index) != 36864:
        raise ValueError("Serie de referencia incompleta")
    return index


def observations(stage):
    prior = reference(stage)
    batches = []
    for split in SPLITS[stage]:
        prefix = split + "base"
        root = bank._source(prefix)
        with np.load(
            root / "optica" / (split + "_objetivo.npz"), allow_pickle=False
        ) as src:
            target = src["target"]
            groups = src["seeds"]
        ideal = color660.profile(target.reshape(-1, 101, 13, 3).mean(2))
        for camera in bank.CAMERAS:
            name = split + camera
            rows = bank.rows(name)
            mask = np.asarray([r["origen"] == "general" for r in rows])
            selected = [r for r in rows if r["origen"] == "general"]
            np.testing.assert_array_equal(
                [r["grupo"] for r in selected], np.repeat(groups, 8)
            )
            color = np.load(bank.WORK / (name + "_color.npy"), allow_pickle=False)[mask]
            with np.load(bank.WORK / (name + "_661.npz"), allow_pickle=False) as src:
                neural = np.column_stack([src[k][mask] for k in inferir661.FIELDS])
            physics = np.load(root / (name + "_fisica.npy"), allow_pickle=False)[mask]
            y = np.array([r["verdad"] or r["tardio"] or 0 for r in selected])
            delayed = np.array([r["caso"] == "pendiente" for r in selected])
            event = np.array([r["caso"] == "llega" for r in selected])
            np.testing.assert_array_equal(event, (y > 0) & (y <= 8))
            control = ~(event | delayed)
            # Las etiquetas, el orden y la familia quedan fuera de las entradas.
            batches.append(
                {
                    "cola": color[:, [color660.FIELDS.index("hybrid_end")]],
                    "perfil": color[:, -len(color660.PROFILE) :],
                    "ideal": ideal,
                    "multivariable": np.column_stack([color, neural, physics]),
                    "group": np.repeat(groups, 8),
                    "y": y,
                    "late": delayed,
                    "control": control,
                    "arrive": event,
                    "baseline": np.array(
                        [prior[(name, r["id"])] if prior else np.nan for r in selected]
                    ),
                }
            )
    data = {k: np.concatenate([b[k] for b in batches]) for k in batches[0]}
    if not all(np.isfinite(data[k]).all() for k in INPUTS):
        raise ValueError("Features incompletas")
    assert data["perfil"].shape == data["ideal"].shape
    assert len(np.unique(data["group"])) == 1536 and len(data["y"]) == 36864
    return data


def labels(data):
    y = data["y"]
    # El bin 100 contiene los cruces posteriores, el 101 los controles
    # conocidos por simulación y -1 señala censura a los diez segundos.
    bins = np.ceil(10 * y).astype(int) - 1
    return np.where(data["control"], N + 1, np.where(y > 0, bins, -1))


def survival_loss(output, index):
    logp = output.log_softmax(1)
    known = logp.gather(1, index.clamp_min(0)[:, None])[:, 0]
    censored = logp[:, N:].logsumexp(1)
    nll = -torch.where(index < 0, censored, known)
    t = torch.arange(N, device=index.device)
    empirical = (index[:, None] >= 0) & (index[:, None] <= t)
    crps = (logp[:, :N].exp().cumsum(1) - empirical.float()).square().mean(1)
    return (nll + 6 * crps).mean()


def network(width):
    return nn.Sequential(
        nn.Linear(width, 96),
        nn.SiLU(),
        nn.Linear(96, 64),
        nn.SiLU(),
        nn.Linear(64, N + 2),
    )


def train(x, index, seed):
    torch.manual_seed(seed)
    net = network(x.size(1))
    opt = torch.optim.AdamW(net.parameters(), lr=0.004)
    for epoch in range(28):
        if epoch == 22:
            opt.param_groups[0]["lr"] = 0.001
        for ix in torch.randperm(len(x)).split(768):
            loss = survival_loss(net(x[ix]), index[ix])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    return net.eval()


def read(p):
    if p.ndim != 2 or p.shape[1] != N + 2 or not np.isfinite(p).all() or (p < 0).any():
        raise ValueError("Distribución inválida")
    np.testing.assert_allclose(p.sum(1), 1, atol=2e-5)
    law = p[:, :80].astype(float)
    cumulative = law.cumsum(1)
    half = cumulative[:, -1] / 2
    ix = np.argmax(cumulative >= half[:, None], axis=1)
    i = np.arange(len(law))
    binprob = law[i, ix]
    # Interpolación uniforme dentro de cada intervalo.
    t = (
        ix + 1 - np.clip((cumulative[i, ix] - half) / np.maximum(binprob, 1e-30), 0, 1)
    ) / 10
    score = np.sum(law * (np.abs(T[None, :80] - t[:, None]) < 0.5), axis=1)
    return t, score


def threshold(values, allowed):
    return -1.0 if allowed >= len(values) else float(np.sort(values)[::-1][allowed])


def calibrate(data, score):
    before = np.isfinite(data["baseline"])
    strict = threshold(score[~before & ~data["arrive"]], 0)
    trade = max(
        threshold(score[k], int(before[k].sum()))
        for k in (data["control"], data["late"])
    )
    return {"ampliar": strict, "sustituir": trade}


def stats(data, pred):
    prev = data["baseline"]
    before = np.isfinite(prev)
    now = np.isfinite(pred)
    arrival = data["arrive"]
    valid = arrival & now
    error = abs(pred - data["y"])
    hit = valid & (error < 0.5)
    slow = arrival & (data["y"] >= 6)
    return {
        "llegadas": arrival.sum(),
        "medidas": valid.sum(),
        "aciertos": hit.sum(),
        "mae_s": np.mean(error[valid]) if valid.any() else None,
        "lentas": slow.sum(),
        "medidasLentas": (valid & slow).sum(),
        "aciertosLentos": (hit & slow).sum(),
        "nuevasLentas": (valid & slow & ~before).sum(),
        "perdidasLentas": (before & slow & ~now).sum(),
        "controles": data["control"].sum(),
        "fp": (data["control"] & now).sum(),
        "fpNuevos": (data["control"] & now & ~before).sum(),
        "pendientes": data["late"].sum(),
        "anticipaciones": (data["late"] & now).sum(),
        "anticipacionesNuevas": (data["late"] & now & ~before).sum(),
    }


def restore(path, arm):
    if arm not in INPUTS:
        raise ValueError("Entrada desconocida")
    with np.load(path, allow_pickle=False) as a:
        if str(a["arm"]) != arm:
            raise ValueError("El modelo pertenece a otro brazo")
        mean, scale = a["mean"], a["scale"]
        if mean.ndim != 1 or scale.shape != mean.shape or not (scale > 0).all():
            raise ValueError("Normalización incompatible")
        nets = []
        for i in range(2):
            net = network(len(mean))
            net.load_state_dict(
                {k: torch.from_numpy(a[f"{i}_{k}"]) for k in net.state_dict()}
            )
            nets.append(net.eval())
    return mean, scale, nets


def main():
    torch.set_num_threads(3)
    torch.use_deterministic_algorithms(True)
    WORK.mkdir(exist_ok=True, parents=True)
    fit, cal, test = [observations(stage) for stage in SPLITS]
    if len(set(np.concatenate([a["group"] for a in (fit, cal, test)]))) != 3 * 1536:
        raise ValueError("Familia repetida")
    index = torch.tensor(labels(fit), dtype=torch.long)
    results = []
    stages = [("calibracion", cal), ("evaluacion", test)]
    for stage, data in stages:
        results.append(
            dict(
                serie=stage,
                entrada="663C",
                regla="referencia",
                **stats(data, data["baseline"]),
            )
        )
    cuts = {}
    for arm in INPUTS:
        m = fit[arm].mean(0)
        div = np.maximum(fit[arm].std(0), 1e-6)

        def norm(data, key=arm, center=m, sd=div):
            return torch.tensor(
                ((data[key] - center) / sd).clip(-6, 6), dtype=torch.float32
            )

        x = norm(fit)
        nets = [train(x, index, seed) for seed in (6661, 6662)]
        path = WORK / f"pesos_{arm}.npz"
        np.savez_compressed(
            path,
            arm=arm,
            mean=m,
            scale=div,
            **{
                f"{i}_{k}": v.numpy()
                for i, net in enumerate(nets)
                for k, v in net.state_dict().items()
            },
        )
        mean, scale, loaded = restore(path, arm)
        np.testing.assert_array_equal(mean, m)
        np.testing.assert_array_equal(scale, div)
        with torch.no_grad():
            for old, new in zip(nets, loaded, strict=True):
                torch.testing.assert_close(old(x[:32]), new(x[:32]), rtol=0, atol=0)
            nets = loaded
            for stage, data in stages:
                v = norm(data)
                p = sum(net(v).softmax(1) for net in nets) / len(nets)
                t, s = read(p.numpy())
                if stage == "calibracion":
                    cuts[arm] = calibrate(data, s)
                for mode, cut in cuts[arm].items():
                    candidate = np.where(s > cut, t, np.nan)
                    if mode == "ampliar":
                        candidate = np.where(
                            np.isfinite(data["baseline"]), data["baseline"], candidate
                        )
                    results.append(
                        dict(
                            serie=stage,
                            entrada=arm,
                            regla=mode,
                            **stats(data, candidate),
                        )
                    )
        print(arm, cuts[arm], flush=True)
    with (WORK / "Supervivencia666.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=results[0], lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    (WORK / "Cortes666.json").write_text(
        json.dumps(cuts, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
