"""Verificar integridad, contabilizar GPU por solapamiento de intervalos y conservar los pesos."""

import json
from shutil import copyfile

import numpy as np
import torch
from capas66 import save, sha

from bancos76 import HERE
from bancos76 import HOME as ROOT
from inferir76 import load, predict
from red76 import Net


def assemble():
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    doc = json.loads((ROOT / "entrada.json").read_text())
    assert sha(ROOT / "banco74.npz") == doc["sha256"]
    for p in sorted((ROOT / "gpu").glob("color*.json"), key=lambda p: int(p.stem[5:])):
        c = json.loads(p.read_text())
        i = c["index"]
        model = p.with_suffix(".npz")
        assert p.stem == f"color{i}" and i in range(33)
        assert c["program"] == sha(HERE / "entrenar76.py") and c["model"] == sha(
            HERE / "red76.py"
        )
        assert c["input"] == doc["sha256"] and c["sha256"] == sha(model)
        assert c["train"] == 7104 and c["validation"] == 1248 and c["steps"] >= 100
        assert (
            c["selected"] == min(c["history"], key=lambda v: v["verification"])["step"]
        )
        copyfile(model, out / model.name)
        cards.append(c)
    assert len({r["index"] for r in cards}) == len(cards) == 33
    assert len({r["sha256"] for r in cards}) == len(cards)
    save(HERE / "Entrenamiento.json", cards)
    models = load()
    times = sorted({c[k] for c in cards for k in ("begin", "end")})
    concurrency = {}
    for a, b in zip(times, times[1:]):
        count = sum(c["begin"] <= a < c["end"] for c in cards)
        concurrency[count] = concurrency.get(count, 0.0) + b - a
    summary = dict(
        training=doc,
        networks=len(cards),
        peak=max(concurrency),
        peakSeconds=concurrency[max(concurrency)],
        concurrency=concurrency,
        seconds=times[-1] - times[0],
        active=sum(c["end"] - c["begin"] for c in cards),
        presentations=sum(c["examples"] for c in cards),
        steps=sum(c["steps"] for c in cards),
    )
    print(summary, flush=True)
    save(ROOT / "actividad.json", summary)
    with np.load(ROOT / "banco74.npz", allow_pickle=False) as f:
        x = f["verifica_x"][-18:]
    y = predict(models, x[:1])
    error = float(abs(y - predict(models, x)[:1]).max())
    assert error < 0.0002
    longest = 0.0
    with torch.inference_mode():
        a = torch.from_numpy(x[:2]).float()
        alt = a.clone()
        alt[:, 26:] = 0.0
        for m in models:
            local = a.clone()
            local[..., :3] += 16
            local[..., 9:12] -= 4
            assert torch.equal(m.illumination(a)[0], m.illumination(local)[0])
            neighbor = a.clone()
            neighbor[..., 3:9] += 3
            assert not torch.equal(m.illumination(a)[0], m.illumination(neighbor)[0])
            p = m(a)[1][:, :26]
            d = float((m(alt)[1][:, :26] - p).abs().max())
            longest = max(longest, d)
    assert longest < 1e-4
    sensitivity = []
    for i in range(33):
        m = Net(i).eval()
        a = torch.randn(2, 38, 13, 24, requires_grad=True)
        z = m(a)[0]
        z.sum().backward()
        assert torch.isfinite(a.grad).all()
        sensitivity.append(float(a.grad[..., 18:23].abs().sum()))
        assert (sensitivity[-1] > 0) == m.full
    gpu_delta = None
    if torch.backends.mps.is_available():
        cpu, curves = predict(models, x, trace=True)
        device, other = predict([m.to("mps") for m in models], x, trace=True)
        gpu_delta = dict(
            output=float(abs(cpu - device).max()),
            curves=float(abs(curves - other).max()),
        )
        assert max(gpu_delta.values()) < 0.001, gpu_delta
    else:
        cpu = predict(models, x)
    from red75 import LIMITS

    assert np.allclose(cpu[:, :, 13:17].sum(2), 1, atol=1e-5)
    assert np.allclose(
        cpu[:, :, 21], (cpu[:, :, 9:13] * cpu[:, :, 13:17]).sum(2), atol=1e-5
    )
    for j, (lo, hi) in enumerate(LIMITS):
        assert (
            cpu[:, :, 9 + j].min() >= lo - 1e-5 and cpu[:, :, 9 + j].max() <= hi + 1e-5
        )
    assert (cpu[:, :, 17:21] >= 0).all() and (cpu[:, :, 27] <= 0).all()
    save(
        HERE / "Pruebas.json",
        dict(
            referenceIsolation=len(models),
            support=True,
            convex=True,
            batchChange=error,
            cpuMps=gpu_delta,
            causalPrefix=longest,
            gradientTests=len(sensitivity),
            auxiliaryViews=sum(v > 0 for v in sensitivity),
        ),
    )


if __name__ == "__main__":
    torch.set_num_threads(2)
    assemble()
