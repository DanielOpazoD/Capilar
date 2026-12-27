"""Diagnóstico sin umbral. Las redes puntúan cada película antes de formar los pares."""

import json
import time

import numpy as np
import torch
from capas66 import save
from inferir73 import load as previous
from ordenar73 import raw

from banco74 import HERE, HOME, TEST
from base74 import NEW
from evidencia74 import aggregate
from inferir74 import load, predict
from politica74 import check


@torch.inference_mode()
def compare(group, name, old, new, device):
    out = HOME / f"pares-{group}-{name}.json"
    if out.exists():
        return json.loads(out.read_text())
    root = HOME / group
    paths = [root / (name + ".json"), root / "puntos" / name / "index.json"]
    for _ in range(900):
        if all(p.is_file() for p in paths):
            break
        time.sleep(4)
    scenes, features, values = raw(root, name)
    indices = [
        k
        for i in range(0, len(values), 6)
        for k in (i, i + 2)
        if features[k]["nuevo"] == features[k + 1]["nuevo"] == "ok"
    ]
    pairs = []
    for j in range(0, len(indices), 48):
        ix = indices[j : j + 48]
        batch = values[np.array([[k, k + 1] for k in ix]).flatten()]
        batch = np.pad(
            batch, ((0, 96 - len(batch)), (0, 0), (0, 0), (0, 0)), mode="edge"
        )
        d = torch.from_numpy(batch).float().to(device)
        a = torch.stack([m(d)[0] for m in old], 1).cpu().numpy()
        b = predict(new, batch)
        for idx, k in enumerate(ix):
            t = idx * 2
            r = scenes[k]
            assert r["T"] and not scenes[k + 1]["T"]
            shift = features[k]["start"] - r["start"]
            z = np.median(aggregate(b[t]), axis=0)
            p = dict(
                group=group,
                key=r["key"],
                seed=r["seed"],
                T=r["T"],
                factor=r["amplitude"],
                glove=r["glove"],
                mode=r["mode"],
            )
            p["times"] = [
                float(np.median(a[t, :, 1:3]) + shift),
                float(0.6 * z[1] + 0.4 * z[2] + shift),
            ]
            p["rank"] = [
                bool(v[t, :, 0].mean() > v[t + 1, :, 0].mean()) for v in (a, b)
            ]
            p["families"] = [
                bool(b[t, f::3, 0].mean() > b[t + 1, f::3, 0].mean()) for f in range(3)
            ]
            pairs.append(p)
    save(out, pairs)
    print(group, name, len(pairs), flush=True)
    return pairs


def summary(rows):
    er = np.abs(
        np.array([r["times"] for r in rows]) - np.array([r["T"] for r in rows])[:, None]
    )
    vs = np.array([r["rank"] for r in rows])
    return dict(
        n=len(rows),
        mae=er.mean(0).tolist(),
        hits=(er < 0.50).sum(0).tolist(),
        ordered=vs.sum(0).tolist(),
        only73=int((vs[:, 0] & ~vs[:, 1]).sum()),
        only74=int((~vs[:, 0] & vs[:, 1]).sum()),
        architectures=np.sum([r["families"] for r in rows], axis=0).tolist(),
    )


if __name__ == "__main__":
    check()
    torch.set_num_threads(1)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    a, b = ([m.to(device) for m in nets] for nets in (previous(), load()))
    rows = [p for g in NEW for k in TEST for p in compare(g, k, a, b, device)]
    groups = {
        "todos": rows,
        "bajaAmplitud": [r for r in rows if r["factor"] == 0.62],
        "corto": [r for r in rows if r["T"] < 5.5],
        "lento": [r for r in rows if r["T"] >= 6],
        "rebote": [r for r in rows if r["mode"] == "rebote"],
        "sinRebote": [r for r in rows if r["mode"] != "rebote"],
    }
    save(HERE / "Representacion.json", {k: summary(v) for k, v in groups.items()})
