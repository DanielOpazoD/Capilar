"""Generar predicciones con el lector sellado antes de cruzar con las referencias."""

import numpy as np
import torch
from datos186 import A, ROOT, W, read, write, transform
from sello190 import verify
from inferir189 import infer, phase188, net
from lector190 import emit, process
from comparar191 import examine, ablate


@torch.inference_mode()
def curves(x):
    # Pronóstico abierto a un segundo, renovado en cada corte, en el mismo perfil retrospectivo.
    seq = []
    for i in range(0, len(x), 64):
        v = torch.tensor(x[i : i + 64])
        forecast = []
        for j in range(4, 8):
            c, p = net(j).forecast(v)
            forecast.append(p)
        seq.extend(
            torch.stack([c.mean(2), torch.stack(forecast).mean(0).mean(2)], 1)
            .numpy()
            .round(6)
            .tolist()
        )
    return seq


def one(name):
    with np.load(W / f"previo{name}.npz") as f:
        keys = f["keys"].tolist()
        x = transform(f["atlas"])
        a = {k: f[k] for k in f.files if k not in ("keys", "atlas")}
    z, err = infer(x)
    rows = read(W / "banco" / name / "Lecturas.json")
    rr = [r for r in rows if r["idx"] is not None]
    assert [r["key"] for r in rr] == keys
    geo = [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    pred = emit(a, z, err, geo, [r["onset"] for r in rr])
    if name == "estres":
        with np.load(W / "ventanas/191.npz") as f:
            assert keys == f["keys"].tolist()
            ext = f["x"]
        np.testing.assert_allclose(x[:, :, :66], ext[:, ::2], rtol=0.0001, atol=2e-5)
        mid = phase188(ext)
        traces = curves(x)
    for i, r in enumerate(pred):
        r["predictions"] = {
            k: q.tolist()
            for k, q in zip(["uniforme", "pareada", "pronostico", "angular"], z[i])
        }
        r["predictions"]["conjunto"] = z[i].mean(0).tolist()
        r["errorForecast"] = err[i, :2].tolist()
        if name == "estres":
            r["predictions"]["doble"] = ((mid[i] + z[i, 2]) * 0.5).tolist()
            r["trace"] = traces[i]
    lookup = dict(zip(keys, pred, strict=True))
    contrast = (
        {r["key"]: r["tissue81"] for r in read(W / "banco/estres/reto.json")}
        if name == "estres"
        else {}
    )
    for r in rows:
        item = {k: r[k] for k in ("key", "seed", "T", "start", "slot", "idx")}
        item.update(bank=name, contrast=contrast.get(r["key"]))
        item.update(
            lookup.get(
                r["key"],
                dict.fromkeys(["178", "182", "184", "190"])
                | dict(route190="sin seguimiento"),
            )
        )
        yield item


def regression():
    with np.load(W / "pairs.npz") as f:
        pred = process(f["raw"], f["x"], f["h"], f["g"], f["starts"])
        lookup = dict(zip(f["keys"].tolist(), pred, strict=True))
    data = []
    for r in read(A / "contraste/Manifiesto.json"):
        item = {k: r[k] for k in ("key", "seed", "T", "start", "slot")}
        item.update(contrast=r["tissue81"])
        item.update(
            lookup.get(
                r["key"],
                dict.fromkeys(["178", "182", "184", "190"])
                | dict(route190="sin registro"),
            )
        )
        data.append(item)
    return data


if __name__ == "__main__":
    torch.set_num_threads(2)
    verify()
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("Ya se evaluó esta serie")
    rows = []
    for name in ("173", "deriva", "estres"):
        rows.extend(one(name))
        print("leídas", len(rows), flush=True)
    other = regression()
    verify()
    write(ROOT / "Lecturas.json", rows)
    write(ROOT / "Regresion.json", other)
    write(ROOT / "Resultado.json", examine(rows, other))
    write(ROOT / "Brazos.json", ablate(rows))
    print("Examen 191 terminado")
