"""La trayectoria latente es solo una etiqueta auxiliar de entrenamiento."""

import numpy as np
from rutas204 import ROOT, U, V, BUILD, W, B, read, write
from datos192 import selected


def labels(folder, keys):
    files = (
        ["Manifiesto"]
        if folder.name == "continuo"
        else ["prueba", "testigo"]
        if folder.name.isdigit()
        else ["reto"]
    )
    meta = {r["key"]: r for f in files for r in read(folder / (f + ".json"))}
    truth = {}
    if folder.name != "continuo":
        with np.load(folder / "referencia.npz") as f:
            truth = dict(zip(f["keys"], f["d"], strict=True))
            assert set(truth) == set(meta)
    out = []
    for k in keys:
        if k not in meta:
            continue
        r = meta[k]
        near = r["case"] == "parada" and 0.1 < r["ceiling"] <= 0.15
        valid = k in truth and r["case"] != "nulo"
        out.append(
            (k, np.array([near, valid, *(truth[k] if valid else np.zeros(38))], "f"))
        )
    return dict(out)


def historical(k):
    with np.load(B / f"z{k}.npz") as z:
        keys = z["keys"].tolist()
    state = {}
    for name in (str(k), "deriva", "estres"):
        state.update(labels(BUILD / f"ciclos{k - 5}" / name, keys))
    return np.stack([state[k] for k in keys])


def main():
    parts = {}
    report = {}
    with np.load(W / "continuo/perfiles.npz") as f:
        keys = f["keys"][selected(f)]
        state = labels(W / "continuo", keys)
        newer = np.stack([state[k] for k in keys])
    with np.load(V / "banco201.npz") as f:
        for group, ks in [("entrena", [125, 131, 137]), ("verifica", [143])]:
            labs = [historical(k) for k in ks]
            if group == "entrena":
                labs.append(newer)
            labels_combined = np.concatenate(labs)
            x = f[group + "_x"]
            y = np.concatenate([f[group + "_label"], labels_combined], 1)
            assert y.shape == (len(x), 44) and np.isfinite(y).all()
            assert not np.any((y[:, 0] > 0) & (y[:, 4] > 0))
            assert not np.any(y[y[:, 5] == 0, 6:])
            parts[group + "_x"] = x
            parts[group + "_label"] = y
            report[group] = dict(
                total=len(y),
                positives=int(y[:, 0].sum()),
                near=int(y[:, 4].sum()),
                curves=int(y[:, 5].sum()),
            )
    np.savez(U / "banco207.npz", **parts)
    print(report)
    write(ROOT / "Banco207.json", report)


if __name__ == "__main__":
    main()
