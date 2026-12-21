"""Evaluación congelada. Separar lectura de color y unión de metadatos."""

import torch, numpy as np
from datos180 import W, ROOT, read, write, tracked, baseline, views, labels
from atlas181 import folders, batch
from mascara181 import build
from inferencia174 import infer as old
from inferir183 import infer, add
from lectura184 import emit
from reloj178 import clocks
from comparar185 import compare_all
from sello184 import verify
from concurrent.futures import ProcessPoolExecutor


def prepare_old():
    verify()
    torch.set_num_threads(2)
    x = np.concatenate([np.load(k / "x.npy") for k in folders(185)]).astype("f")
    x[:, :, :178] = 0
    np.savez(W / "anterior185.npz", **old(x))
    print("Observaciones 178", len(x), flush=True)


def score(p, y, t):
    m = p.cumsum(1)[:, :38]
    q = 1 - p[:, -1]
    ok = y < 38
    return dict(
        n=len(y),
        brier=float(np.mean((q - ok) ** 2)),
        rps=float(np.mean((m - (y[:, None] <= np.arange(38))) ** 2)),
        nll=float(-np.log(np.maximum(1e-9, p[np.arange(len(y)), y])).mean()),
        controls=int((~ok).sum()),
        controlsOver90=int(((q > 0.90) & ~ok).sum()),
        sensitivity90=float((q[ok] > 0.90).mean()),
    )


def score_arms(z, rr):
    y, t = labels(rr)
    configs = z.reshape(len(z), 4, 2, 39).mean(2)
    banks = np.array([r["bank"] for r in rr])
    indexes = {
        "total": np.ones(len(rr), bool),
        "principal": banks == "173",
        "deriva": banks == "deriva",
        "estres": banks == "estres",
    }
    return {
        key: {
            name: score(configs[ix, j], y[ix], t[ix])
            for j, name in enumerate(
                ["uniforme66", "uniforme192", "activo66", "activo192"]
            )
        }
        for key, ix in indexes.items()
    }


def main():
    verify()
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("El examen ya se realizó")
    torch.set_num_threads(2)
    with ProcessPoolExecutor(3) as pool:
        jobs = [
            pool.submit(prepare_old),
            pool.submit(batch, 185),
            pool.submit(build, 185),
        ]
        for task in jobs:
            task.result()
    rows = []
    for folder in folders(185):
        for r in read(folder / "Lecturas.json"):
            r["bank"] = folder.name
            rows.append(r)
    rr = tracked(rows)
    ids = [r["key"] for r in rr]
    h, g = clocks(rr)
    with np.load(W / "anterior185.npz") as f:
        a = baseline(h, g, dict(f))
    with np.load(W / "robusto185.npz") as f:
        assert ids == f["keys"].tolist()
        a["clean"] = (f["red"] + f["fisica"]) * 0.5
    with np.load(W / "celdas185.npz") as f:
        assert ids == f["keys"].tolist()
        x = f["x"]
    a["signal"] = views(x)
    z = infer(x)
    add(a, z)
    np.savez(W / "evaluacion185.npz", **a, z=z)
    geom = [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    predictions = iter(
        emit(a, read(ROOT / "Politica.json"), geom, [r["onset"] for r in rr])
    )
    stress = {r["key"]: r["tissue81"] for r in read(W / "banco/estres/reto.json")}
    data = []
    for r in rows:
        item = {k: r[k] for k in ("key", "bank", "seed", "slot", "T", "start", "idx")}
        item.update(
            {
                "136": r["last"],
                "166": r["prior166"],
                "172": r["event"],
                "contrast": stress.get(r["key"]),
            }
        )
        if r["idx"] is not None:
            item.update(next(predictions))
        else:
            item.update(
                dict.fromkeys(["178", "mediana", "180", "181", "182", "184"]),
                route="sin seguimiento",
            )
        data.append(item)
    assert next(predictions, None) is None
    write(ROOT / "Lecturas.json", data)
    write(ROOT / "Brazos.json", score_arms(z, rr))
    write(ROOT / "Resultado.json", compare_all(data))
    verify()


if __name__ == "__main__":
    main()
