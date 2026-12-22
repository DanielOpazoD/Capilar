"""Respuestas del conjunto a degradaciones controladas en la selección 143."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inferir252 import infer, individuos
from train252 import quantize, plateau, geometry, perturb_green

from comprobar import HERE, read, require, sha

SEED = 2169001


def perturbations(x, y):
    """Fijar escenarios idénticos para todos los modelos y para cada par."""
    generator = torch.Generator().manual_seed(SEED)
    rows = torch.arange(len(y))
    positive = torch.where(y[:, 2] >= 0)[0]
    partner = y[positive, 2].long()
    require(len(positive) == len(partner.unique()) == 480, "Pares")
    # Redondeo a 7 bits al 100 %. Mismo ensayo de 216.
    rest = 0.30 + 0.40 * torch.rand(len(y), 1, 15, 3, generator=generator)
    rest[partner] = rest[positive]
    rounded = x.clone()
    a = rounded[:, :, :14].unflatten(-1, (2, 7))
    b = rounded[:, :, 14:66].unflatten(-1, (13, 4))
    signal = torch.cat([a[..., :3], b[..., :3]], 2)
    new = quantize(signal, rest, 127.0)
    a[..., :3] = new[:, :, :2]
    b[..., :3] = new[:, :, 2:]
    # Repetir una ventana completa, en vez de incorporar una fracción de la anterior.
    t = torch.randint(1, 37, (len(y),), generator=generator)
    t[partner] = t[positive]

    def repeat(v):
        w = v.clone()
        w[rows, t] = v[rows, t - 1]
        return w

    # Inyectar fuga cromática en uno o ambos testigos. Se conserva el promedio RGB.
    r = x[:, :, :14].unflatten(-1, (2, 7))[..., :3]
    tissue = x[:, :, 14:66].unflatten(-1, (13, 4))[..., :3]
    difference = tissue - r.mean(2, keepdim=True)
    chroma = difference - difference.mean(-1, keepdim=True)

    def leak(channels):
        v = x.clone()
        ref = v[:, :, :14].unflatten(-1, (2, 7))
        ref[:, :, channels, :3] += 0.5 * chroma.mean(2, keepdim=True)
        return v

    def contrast(scale, jitter):
        v = x.clone()
        roi = v[:, :, 14:66].unflatten(-1, (13, 4))
        roi[..., :3] += (scale - 1) * chroma + jitter
        return v

    noise = torch.randn(tissue.shape, generator=generator) * 0.05
    noise[partner] = noise[positive]
    for name, z in [
        ("clean", x),
        ("levels", rounded),
        ("temporal", repeat(x)),
        ("combined", repeat(rounded)),
        ("halo", leak(slice(0, 1))),
        ("shaft", leak(slice(1, 2))),
        ("both", leak(slice(0, 2))),
        ("low", contrast(0.5, 0)),
        ("jitter", contrast(1.0, noise)),
        ("lowJitter", contrast(0.5, noise)),
    ]:
        require(z.isfinite().all(), "Entrada")
        if name != "clean":
            require((z != x).any(), "Perturbación vacía")
        yield name, z

    # Pérdida de contraste en el tiempo con un cruce que se aproxima al final.
    axis = torch.arange(x.shape[1], dtype=x.dtype) * 0.25 + 0.5
    gain = 0.60 - 0.30 * torch.tanh((axis - 6.5) / 0.65)
    yield "quarter", contrast(0.25, 0)
    yield "quarterNoise", contrast(0.25, noise)
    yield "fade", contrast(gain[None, :, None, None], 0)
    yield "weakGreen", perturb_green(contrast(0.5, 0), -0.12)
    # Cambios tardíos, fijados sin consultar las etiquetas ni la fecha de cruce.
    ramp = 0.08 * (0.5 + 0.5 * torch.tanh((axis - 7.4) / 0.35))
    for direction, name in [(1, "latePlus"), (-1, "lateMinus")]:
        v = x.clone()
        v[:, :, 15:34:4] += direction * ramp[None, :, None]
        yield name, v
    v = x.clone()
    v[:, -6:] = x[:, -7:-6]
    yield "frozenTail", v
    # Cambio de referencia a mitad de la secuencia y réplica inversa.
    halo = leak(slice(0, 1))
    shaft = leak(slice(1, 2))
    first = torch.arange(x.shape[1])[None, :, None] < 19
    yield "switch", torch.where(first, halo, shaft)
    yield "reverse", torch.where(first, shaft, halo)
    # El perfil del pulpejo cambia sin variar rojo ni azul.
    plus = perturb_green(x, 0.12)
    minus = perturb_green(x, -0.12)
    yield "greenPlus", plus
    yield "greenMinus", minus
    # Específicos de 242. Pulso local, deriva de los testigos y caso compuesto.
    axis = torch.arange(x.shape[1], dtype=x.dtype) * 0.25 + 0.5
    pulse = 0.22 * torch.exp(-0.5 * ((axis - 6.25) / 0.55).square())
    w = x.clone()
    w[:, :, 15:34:4] += pulse[None, :, None]
    yield "greenPulse", w
    for name, index in (("greenHalo", 1), ("greenShaft", 8)):
        w = x.clone()
        w[:, :, index] += (plus - x)[:, :, 15]
        yield name, w
    yield "greenSwitch", perturb_green(torch.where(first, halo, shaft), 0.12)
    # Ensayos previos. En cada pareja la perturbación se induce con igual trayectoria.
    points, _ = geometry()
    phase = torch.linspace(0, 1, x.shape[1])[None, :, None, None]
    params = torch.rand(len(y), 1, 1, 5, generator=generator)
    params[partner] = params[positive]
    sign = torch.sign(params[..., :1] - 0.5)
    offset = params[..., 1:2]
    wave = torch.sin(2 * torch.pi * (phase + offset))
    light = (0.5 + wave) * (params[..., 2:5] - 0.5) * 1.2

    def slope():
        # Gradiente de luz externo. Tinte y oscilación correlacionados espacialmente.
        v = x.clone()
        axis = torch.cat([torch.cos(offset * 6.2832), torch.sin(offset * 6.2832)], -1)
        angle = (points * axis).sum(-1, keepdim=True)
        v[:, :, 14:66].unflatten(-1, (13, 4))[..., :3] += 0.25 * angle * light
        v[:, :, 7:10] -= 0.25 * light.squeeze(2)
        return v

    def common():
        v = x.clone()
        v[:, :, :14].unflatten(-1, (2, 7))[..., :3] += light
        v[:, :, 14:66].unflatten(-1, (13, 4))[..., :3] += light
        return v

    def glint(roi):
        # Fuente casi blanca reflejada sobre un parche. Incidencia en RGB lineal,
        # con saturación. Se usa el mismo reposo virtual por pareja que en levels.
        a = roi[..., :3]
        b = ((rest[:, :, 2:] + 0.055) / 1.055).pow(2.4) + 0.012
        lin = b * torch.exp(a * 0.25) - 0.012
        point = torch.cat([sign * (phase - 0.5) * 4, offset * 2 - 1 + 0 * phase], -1)
        patch = torch.exp(-((point - points) ** 2).sum(-1, keepdim=True) / 0.42)
        intensity = (0.18 + 0.20 * params[..., 2:3]) * patch
        changed = (lin + intensity).clamp(0.0, 1.0)
        # Si el reposo virtual de partida no explica la intensidad, conservar el dato.
        return torch.where(
            (lin >= 0) & (lin <= 1), 4 * torch.log((changed + 0.012) / b), a
        )

    def shift(v, degree):
        # Mezcla temporal de vecinos de la misma corona al desalinear el mapa.
        z = v.clone()
        for block in [
            z[:, :, 14:66].unflatten(-1, (13, 4)),
            z[:, :, 66:].unflatten(-1, (13, 2)),
        ]:
            for begin, end in [(1, 5), (5, 13)]:
                ring = block[:, :, begin:end]
                # Ángulo máximo de 33,75° en ambas coronas. No gira el eje de gradientes.
                amount = wave.abs() * degree * (end - begin) / 8
                neighbor = torch.where(wave > 0, ring.roll(1, 2), ring.roll(-1, 2))
                ring.copy_(ring + amount * (neighbor - ring))
        return z

    def occlusion(quality):
        z = x.clone()
        roi = z[:, :, 14:66].unflatten(-1, (13, 4))
        point = torch.cat([sign * (phase - 0.5) * 4, offset * 2 - 1 + 0 * phase], -1)
        patch = (((point - points) ** 2).sum(-1, keepdim=True) < 0.9).float()
        # Recubrimiento gris aproximado proyectado en datos normalizados.
        cover = (params[..., 2:5] - 0.5) * 1.2
        roi[..., :3] += patch * (cover - roi[..., :3])
        if quality:
            roi[..., 3:] *= 1 - patch
        z[:, :, 66:].unflatten(-1, (13, 2)).mul_(1 - patch)
        return z

    flare = x.clone()
    region = flare[:, :, 14:66].unflatten(-1, (13, 4))
    region[..., :3] = glint(region)
    for name, build in [
        ("gradient", slope),
        ("global", common),
        ("glint", lambda: flare),
        ("ring", lambda: shift(x, 0.75)),
        ("glintRing", lambda: shift(flare, 0.75)),
        ("occluded", lambda: occlusion(True)),
        ("hiddenQuality", lambda: occlusion(False)),
    ]:
        value = build()
        require(
            value.isfinite().all() and (value != x).any(), "Perturbación incorrecta"
        )
        yield name, value


def forecast(z):
    pmf = z[:, :38]
    probability = pmf.sum(1)
    mid = np.arange(38) * 0.25 + 0.375
    time = (pmf @ mid) / np.maximum(probability, 1e-20)
    return probability, time


def summarize(y, z, base, index, control_arm):
    events = y[:, 0] > 0
    controls = ~events
    ix = np.flatnonzero(y[:, 2] >= 0)
    partner = y[ix, 2].astype(int)
    p, t = forecast(z)
    p0, t0 = forecast(base)
    reference_p, reference_t = forecast(control_arm)
    reference_hits = events & (abs(reference_t - y[:, 1]) < 0.5)
    reference_high = controls & (reference_p > 0.90)
    d = t - y[:, 1]
    hits = events & (abs(d) < 0.5)
    old = events & (abs(t0 - y[:, 1]) < 0.5)
    high = controls & (p > 0.90)
    before = controls & (p0 > 0.90)
    diff = abs(t[events] - t0[events])
    # Un empate dentro de la tolerancia numérica no separa los pares.
    gap = p[ix] - p[partner]
    # Ordenar bien a los gemelos y separar sus probabilidades con un
    # umbral común son propiedades distintas.
    event_high = p[ix] > 0.90
    control_high = p[partner] > 0.90
    truth = events[:, None] & (y[:, 1:2] <= (0.5 + 0.25 * np.arange(38)))
    groups = []
    for a, b in [(0, 3), (3, 6), (6, 8), (8, 10)]:
        mask = events & (y[:, 1] >= a) & (y[:, 1] < b)
        groups.append(
            {
                "from": a,
                "until": b,
                "n": int(mask.sum()),
                "mae": float(abs(d[mask]).mean()),
                "bias": float(d[mask].mean()),
                "hit": int(hits[mask].sum()),
            }
        )
    return {
        "family": index,
        "rps": float(np.square(np.cumsum(z[:, :38], axis=1) - truth).mean()),
        "brier": float(np.square(p - events).mean()),
        "brierHalf": float(np.square(z[:, 39] - hits).mean()),
        "pairs": int((gap > 1e-6).sum()),
        "pairTable": {
            "onlyEvent": int((event_high & ~control_high).sum()),
            "onlyControl": int((~event_high & control_high).sum()),
            "both": int((event_high & control_high).sum()),
            "neither": int((~event_high & ~control_high).sum()),
        },
        "ties": int((abs(gap) <= 1e-6).sum()),
        "medianGap": float(np.median(gap)),
        "mae": float(abs(d[events]).mean()),
        "hits": int(hits.sum()),
        "lost": int((old & ~hits).sum()),
        "gained": int((~old & hits).sum()),
        "over90": int(high.sum()),
        "controls99": int(((p > 0.99) & controls).sum()),
        "events90": int(((p > 0.90) & events).sum()),
        "events99": int(((p > 0.99) & events).sum()),
        "vsFamily0": {
            "newHighControls": int((high & ~reference_high).sum()),
            "removedHighControls": int((~high & reference_high).sum()),
            "newHits": int((hits & ~reference_hits).sum()),
            "lostHits": int((~hits & reference_hits).sum()),
        },
        "added": int((high & ~before).sum()),
        "removed": int((~high & before).sum()),
        "displacement": float(diff.mean()),
        "displacement95": float(np.quantile(diff, 0.95)),
        "duration": groups,
    }


def calibration(y, z):
    stable, valid = [d.numpy() for d in plateau(y)]
    target = stable[valid]
    prob = z[valid, 156]
    near = y[:, 4].numpy() > 0
    residual = z[:, 41]
    return dict(
        known=int(valid.sum()),
        positive=int(target.sum()),
        brier=float(np.square(prob - target).mean()),
        constant=float(np.var(target.astype(float))),
        recall90=int((target & (prob > 0.90)).sum()),
        false90=int((~target & (prob > 0.90)).sum()),
        halted=int((near & (z[:, 156] > 0.90)).sum()),
        nearBrier=float(np.square(residual - near).mean()),
        nearRecall90=int((near & (residual > 0.90)).sum()),
        nearFalse90=int((~near & (residual > 0.90)).sum()),
        highOnHalt=int((near & (z[:, :38].sum(1) > 0.90)).sum()),
    )


def sensitivity(samples):
    # La perturbación actúa antes del promedio de las dos semillas de una familia.
    base, plus, minus = [
        samples[k][:, :, :39] for k in ("clean", "greenPlus", "greenMinus")
    ]
    delta = 0.25 * (abs(base - plus) + abs(base - minus)).sum(2)
    result = []
    for j in range(4):
        ix = slice(2 * j, 2 * j + 2)
        actual = delta[:, ix].mean(1)
        expected = samples["clean"][:, ix, 157].mean(1)
        bins = []
        for group in np.array_split(np.argsort(expected, kind="stable"), 4):
            bins.append(
                dict(
                    n=len(group),
                    prediction=float(expected[group].mean()),
                    observed=float(actual[group].mean()),
                )
            )
        result.append(
            dict(
                family=j,
                mean=float(actual.mean()),
                prediction=float(expected.mean()),
                mae=float(abs(actual - expected).mean()),
                mse=float(np.square(actual - expected).mean()),
                constant=float(np.var(actual)),
                correlation=float(np.corrcoef(actual, expected)[0, 1]),
                quartiles=bins,
            )
        )
    return result


def subset(y, p, t, halt):
    # Los índices se aplican después de la inferencia para puntuar el mismo par.
    candidate = np.flatnonzero((y[:, 1] >= 6) & (y[:, 1] < 8) & (y[:, 2] >= 0))
    partners = y[candidate, 2].astype(int)
    use = y[partners, 4] > 0
    pos, neg = candidate[use], partners[use]
    require(len(pos) == len(np.unique(neg)) == 288, "Pares lentos")
    error = t[pos] - y[pos, 1]
    gap = p[pos] - p[neg]
    return dict(
        n=len(pos),
        hits=int((abs(error) < 0.5).sum()),
        mae=float(abs(error).mean()),
        bias=float(error.mean()),
        ordered=int((gap > 1e-6).sum()),
        medianGap=float(np.median(gap)),
        correctAndHigh=int(((p[pos] > 0.9) & (abs(error) < 0.5)).sum()),
        controlHigh=int((p[neg] > 0.9).sum()),
        contradictions=int((p + halt > 1 + 2e-6).sum()),
        joint=int(((p[pos] > 0.9) & (abs(error) < 0.5) & (p[neg] <= 0.9)).sum()),
    )


def boundary(y, p, t, halt):
    # Déficit final real en (0,10, 0,11] equivale a recuperación de 89 a <90 %.
    near = (y[:, 4] > 0) & (y[:, 5] > 0) & (y[:, -1] > 0.10) & (y[:, -1] <= 0.11)
    pos = np.flatnonzero(y[:, 2] >= 0)
    neg = y[pos, 2].astype(int)
    ids = near[neg]
    pos, neg = pos[ids], neg[ids]
    require(near.sum() == 284 and len(pos) == len(np.unique(neg)) == 178, "Frontera")
    gap = p[pos] - p[neg]
    exact = abs(t[pos] - y[pos, 1]) < 0.5
    high = p[pos] > 0.90
    false = p[neg] > 0.90
    veto = halt[neg] > 0.90
    correct = high & exact
    paired = np.r_[pos, neg]
    events = y[:, 0] > 0
    return dict(
        count=int(near.sum()),
        pairs=len(pos),
        late=int((y[pos, 1] >= 6).sum()),
        over90=int((p[near] > 0.90).sum()),
        meanCross=float(p[near].mean()),
        meanHalt=float(halt[near].mean()),
        pairsHigh=int(false.sum()),
        haltHigh=int(veto.sum()),
        eventHigh=int(high.sum()),
        eventHit=int(exact.sum()),
        hitHigh=int(correct.sum()),
        ordered=int((gap > 1e-6).sum()),
        ties=int((abs(gap) <= 1e-6).sum()),
        joint=int((correct & ~false).sum()),
        explicit=int((correct & veto).sum()),
        gap=float(gap.mean()),
        brier=float(np.square(p[paired] - events[paired]).mean()),
        haltBrier=float(np.square(halt[paired] - y[paired, 4]).mean()),
        falseHaltOnEvent=int((halt[events] > 0.9).sum()),
    )


def versus(y, p, t, base):
    event = y[:, 0] > 0
    old = event & (abs(base[:, 1] - y[:, 1]) < 0.5)
    now = event & (abs(t - y[:, 1]) < 0.5)
    near = (y[:, 4] > 0) & (y[:, 5] > 0) & (y[:, -1] > 0.10) & (y[:, -1] <= 0.11)
    before = (~event) & (base[:, 0] > 0.9)
    after = (~event) & (p > 0.9)
    return dict(
        edgeAdded=int((near & after & ~before).sum()),
        edgeRemoved=int((near & before & ~after).sum()),
        gained=int((now & ~old).sum()),
        lost=int((old & ~now).sum()),
        added=int((after & ~before).sum()),
        removed=int((before & ~after).sum()),
    )


@torch.inference_mode()
def evaluate(bank, reference):
    torch.set_num_threads(1)
    digest = sha(bank)
    require(digest == read(HERE / "matrices.json")["input"], "Banco")
    with np.load(bank, allow_pickle=False) as f:
        x, y = [torch.from_numpy(f["verifica_" + k]) for k in ("x", "label")]
    weights = [sha(HERE / "pesos" / f"{i}.npz") for i in range(8)]
    require(
        weights == [c["sha256"] for c in read(HERE / "Entrenamiento.json")], "Pesos"
    )
    record = read(HERE / "Referencia.json")
    require(
        record["input"] == digest and record["matrix"] == sha(reference),
        "Predicciones anteriores",
    )
    with np.load(reference, allow_pickle=False) as f:
        previous = {k: f[k] for k in f.files}
    tests = {}
    samples = {}
    for name, w in perturbations(x, y):
        print(name, file=sys.stderr, flush=True)
        all_rows = individuos(w)
        use_base = name in {
            "clean",
            "low",
            "fade",
            "greenMinus",
            "lateMinus",
            "frozenTail",
        }
        if use_base:
            foundational = individuos(w, foundation=True)
            base = foundational.reshape(len(w), 4, 2, 158).mean(2)
        z = all_rows.reshape(len(w), 4, 2, 158).mean(2)
        require(z.shape == (1915, 4, 158), "Salida")
        np.testing.assert_allclose(z[:, :, :39].sum(-1), 1, atol=1e-5)
        if name in ("clean", "greenPlus", "greenMinus"):
            samples[name] = all_rows
        if name == "clean":
            clean = z
            np.testing.assert_allclose(
                infer(w[:8].flip(0))[::-1], z[:8, :, :156], atol=1e-4
            )
        tests[name] = [
            summarize(y.numpy(), z[:, j], clean[:, j], j, z[:, 0]) for j in range(4)
        ]
        for j, d in enumerate(tests[name]):
            d["maxChange"] = float(abs(z[:, j, :42] - clean[:, j, :42]).max())
            d["plateau"] = calibration(y, z[:, j])
            p, t = forecast(z[:, j])
            d["slow"] = subset(y.numpy(), p, t, z[:, j, 41])
            d["vs250"] = versus(y.numpy(), p, t, previous[name])
            d["boundary"] = boundary(y.numpy(), p, t, z[:, j, 41])
            if use_base:
                pb, tb = forecast(base[:, j])
                ix = slice(2 * j, 2 * j + 2)
                _, raw = forecast(all_rows[:, ix].reshape(-1, 158))
                _, prior = forecast(foundational[:, ix].reshape(-1, 158))
                delta = abs(raw - prior)
                require(
                    float(delta.max()) < 1e-4,
                    "Cambio de distribución condicional por semilla",
                )
                prior_score = np.stack([pb, tb, base[:, j, 41]], 1)
                d["foundation"] = dict(
                    maxChange=float(delta.max()),
                    ensembleShift=float(abs(t - tb).mean()),
                    ensembleMax=float(abs(t - tb).max()),
                    versus=versus(y.numpy(), p, t, prior_score),
                    boundary=boundary(y.numpy(), pb, tb, base[:, j, 41]),
                    hits=int(
                        (
                            (y[:, 0].numpy() > 0) & (abs(tb - y[:, 1].numpy()) < 0.5)
                        ).sum()
                    ),
                    over90=int(((y[:, 0].numpy() == 0) & (pb > 0.90)).sum()),
                )
            require(d["slow"]["contradictions"] == 0, "P(cruce) + P(detención)")
            if name == "global":
                require(d["maxChange"] < 1e-4, "Deriva global")
    return dict(
        input=digest,
        profiles=len(x),
        crossings=int(y[:, 0].sum()),
        seed=SEED,
        weights=weights,
        inference=sha(HERE.parent / "inferir252.py"),
        script=sha(Path(__file__)),
        tests=tests,
        sensitivity=sensitivity(samples),
        reference=sha(HERE / "Referencia.json"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", required=True, type=Path)
    parser.add_argument("--referencia", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.banco, args.referencia), indent=2, allow_nan=False))
