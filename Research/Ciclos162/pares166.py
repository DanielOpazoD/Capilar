"""Descomponer el cambio de color y medir el resultado sobre los mismos 96 pares."""

from pathlib import Path
import numpy as np
import torch
from bancos162 import CACHE, ROOT, read, write
from verificar167 import stats, score, methods
from inferir164 import color
from inferir157 import load as nets157
from campo162 import extra

target = ROOT / "r162"


def paired(delta):
    # Ambos miembros y sus dos versiones viajan con la misma mano.
    v = np.asarray(delta).reshape(96, 2).sum(1)
    rng = np.random.default_rng(166814)
    samples = v[rng.integers(96, size=(10000, 96))].mean(1)
    return dict(
        delta=int(v.sum()), points=(100 * np.quantile(samples, [0.025, 0.975])).tolist()
    )


def observations(keys, folder):
    result = []
    for k in keys:
        with np.load(folder / "raw" / (k + ".npz")) as f:
            result.append(f["x"])
    return np.stack(result)


@torch.inference_mode()
def compare(raw, ref):
    features = extra(raw)
    x = np.pad(features, ((0, 0), (0, 0), (178, 0)))
    direct, g0 = color(x, True)
    adaptive, gain = color(x)
    old = (
        torch.stack(
            [m.recover(torch.tensor(features)) for m in nets157() if m.family % 2]
        )
        .mean(0)
        .numpy()
    )
    assert not g0.any()
    truth = extra(ref)[:, :, 14:].reshape(len(ref), 38, 13, 4)[:, :, :, :3]

    def diff(a):
        return np.abs(a - truth).mean((1, 2, 3))

    before = diff(direct)
    report = {}
    for name, z in (("bypass", direct), ("fixed157", old), ("adaptive164", adaptive)):
        e = diff(z)
        report[name] = dict(
            mae=float(e.mean()),
            improved=int((e < before - 1.0e-6).sum()),
            worse=int((e > before + 1.0e-6).sum()),
        )
    report["gain"] = float(gain.mean())

    # Contraste logarítmico rojo menos verde respecto al color inicial.
    def trace(z):
        return (z[:, :, :, 0] - z[:, :, :, 1]).mean(2)

    return report, trace(direct), trace(adaptive), gain


def run():
    torch.set_num_threads(1)
    keys = [k for x in read(target / "Codec.json") for k in x["keys"]]
    assert len(keys) == len(set(keys)) == 192

    def order(file):
        m = {r["key"]: r for r in read(file)}
        return [m[k] for k in keys]

    c = order(ROOT / "r167/LecturasEstres.json")
    d = order(target / "Lecturasrgb0.json")
    common = []
    for i, (a, b) in enumerate(zip(c, d, strict=True)):
        assert all(
            a[k] == b[k]
            for k in ("key", "seed", "start", "T", "slot", "camera", "glove")
        )
        assert (a["T"] is None) == (i % 2 == 1)
        if a["idx"] is not None and b["idx"] is not None:
            common.append(a["key"])
    rgb = observations(common, CACHE / "codec/rgb0")
    mov = observations(common, CACHE / "estres")
    clean, orig, auto, g0 = compare(rgb, rgb)
    compressed, free, fixed, g = compare(mov, rgb)
    out = dict(
        common=len(common),
        restoration=dict(rgb0=clean, crf27=compressed),
        all={},
        effects={},
    )
    for label, rr in (("crf27", c), ("rgb0", d)):
        out["all"][label] = {m: stats(rr, m) for m in methods}
    for k in ("valid", "hit", "fp"):
        out["effects"][k] = paired(
            [
                int(score(b, b["event"])[k]) - int(score(a, a["event"])[k])
                for a, b in zip(c, d)
            ]
        )
    direct = [
        dict(
            r, event={**r["event"], "t90": r["diagnostic"]["clocks"]["withoutRestore"]}
        )
        if r["event"]
        else r
        for r in d
    ]
    out["declaredDirect"] = stats(direct, "event")
    write(target / "Pares.json", out)
    write(
        target / "Trazas.json",
        {
            k: {
                name: a[j].round(6).tolist()
                for name, a in {
                    "rgb": orig,
                    "autoRGB": auto,
                    "mov": free,
                    "adaptive": fixed,
                    "gain": g,
                    "gainRGB": g0,
                }.items()
            }
            for j, k in enumerate(common)
        },
    )
    print(out["all"]["crf27"]["event"], out["all"]["rgb0"]["event"], flush=True)


if __name__ == "__main__":
    run()
