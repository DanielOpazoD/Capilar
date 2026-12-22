"""Prueba con cinco observaciones de una toma. Sin acceso a etiquetas ni a otros brazos."""

from functools import lru_cache

import numpy as np
import torch

from extraer314 import ROOT, extract, run, want
from train312 import Net


@lru_cache(None)
def network(i):
    net = Net(i // 2)
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return net.eval()


@torch.inference_mode()
def predict(x):
    if x.shape[1:] != (38, 92) or not np.isfinite(x).all():
        raise ValueError("Perfil óptico inválido")
    torch.set_num_threads(1)
    batches = []
    for j in range(0, len(x), 64):
        part = torch.from_numpy(x[j : j + 64]).float()
        scores = []
        for i in range(8):
            p, t, r, l, h, _, _, c = network(i)(part)
            scores.append(
                torch.stack(
                    (p.sigmoid(), t, r[:, -4:].amax(1), c.sigmoid(), t - l, t + h), 1
                )
            )
        batches.append(torch.stack(scores, 1).numpy().astype(float))
    pred = np.concatenate(batches)
    if not np.isfinite(pred).all():
        raise ValueError("Salida neuronal no finita")
    return pred


def summarize(profile):
    # [toma, vista, red, propiedad]. La primera vista es la del lector histórico.
    if profile.ndim != 4 or profile.shape[1:] != (5, 38, 92):
        raise ValueError("Se requieren cinco vistas")
    v = predict(profile.reshape(-1, 38, 92)).reshape(len(profile), 5, 8, 6)
    p, t, r, c, lo, hi = np.moveaxis(v, -1, 0)
    tv = np.median(t, axis=2)
    pv = p.mean(2)
    rt = np.median(r, axis=2)
    relative = profile[:, :, :, 14:66].reshape(len(profile), 5, 38, 13, 4)
    # Contraste contra la falange. Contrastar la pendiente tardía de piel de referencia con la central.
    shaft = profile[:, :, :, 7] - profile[:, :, :, 8]
    center = (relative[:, :, :, :5, 0] - relative[:, :, :, :5, 1]).mean(3)

    def change(u):
        return u[:, :, 10:16].mean(2) - u[:, :, -4:].mean(2)

    touch = change(center)
    control = change(shaft)
    res = {
        "prob": pv.mean(1),
        "originalP": pv[:, 0],
        "minP": pv.min(1),
        "spanP": np.ptp(pv, axis=1),
        "confidence": c.mean(2).min(1),
        "weak": c[:, :, 6:].mean(2).min(1),
        "clock": np.median(tv, axis=1),
        "originalT": tv[:, 0],
        "newT": np.median(tv[:, 1:], axis=1),
        "jitter": abs(tv[:, 3] - tv[:, 4]),
        "spanT": np.ptp(tv, axis=1),
        "spread": t.std((1, 2)),
        "lower": np.median(lo, (1, 2)),
        "upper": np.median(hi, (1, 2)),
        "tail": rt.max(1),
        "bound": np.quantile(r, 0.8, axis=2).max(1),
        "shaft": np.max(abs(control), axis=1),
        "progress": np.min(touch - control, axis=1),
        "agreement": (p > 0.5).mean((1, 2)),
    }
    for family in range(4):
        arm = v[:, 0, 2 * family : 2 * family + 2]
        for i, k in enumerate(("p", "t", "d", "c")):
            res[k + str(family)] = arm[:, :, i].mean(1)
    return res


def evidence(a, paths, cache=True):
    n = len(paths)
    if n != len(a["profile"]):
        raise ValueError("Número incorrecto de tomas")
    wanted = want(a)
    out = [{"track": "fuera"} for _ in range(n)]
    valid = []
    views = []
    for i in np.flatnonzero(wanted):
        if paths[i] is None:
            raise ValueError("Falta video necesario")
        if cache:
            with np.load(run(paths[i]), allow_pickle=False) as f:
                data = {k: f[k] for k in f.files if k != "xy"}
        else:
            data = extract(paths[i])
        out[i] = {"track": str(data["reason"])}
        if out[i]["track"] != "ok":
            continue
        if "start" in a and abs(float(data["onset"]) - a["start"][i]) > 1e-4:
            out[i]["track"] = "retirada"
            continue
        out[i].update(
            {k: float(v) for k, v in data.items() if k not in ("views", "reason", "xy")}
        )
        views.append(np.concatenate([a["profile"][i, None], data["views"]]))
        valid.append(i)
    if valid:
        z = summarize(np.stack(views))
        for j, i in enumerate(valid):
            out[i].update({k: float(x[j]) for k, x in z.items()})
    return out


def features(rows):
    keys = set().union(*(r.keys() for r in rows)) - {"track"}
    x = {k: np.array([r.get(k, 0.0) for r in rows]) for k in keys}
    x["ok"] = np.asarray([r["track"] == "ok" for r in rows], bool)
    return x
