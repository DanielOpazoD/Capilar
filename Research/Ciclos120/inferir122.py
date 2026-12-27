"""Una toma por fila. Sin etiquetas, reloj de comparación ni decisiones de otras manos."""

from bancos120 import *
from pesos122 import load
from evidencia108 import sigmoid
from residual120 import AXIS
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys


def normalized(x):
    z = np.exp(x - x.max(-1, keepdims=True))
    return z / z.sum(-1, keepdims=True)


def decode(out):
    vote, d, coarse, dates, unc, peaks, odds, colors, sizes, classes = out
    n = len(vote)
    dist = normalized(classes)
    mass = dist[:, :, :38]
    p = mass.sum(2)
    pdf = mass / np.maximum(1e-8, p[:, :, None])
    mean = (pdf * AXIS).sum(2)
    var = (pdf * (AXIS - mean[:, :, None]) ** 2).sum(2)
    direct = dates[:, :, -1]
    prob = sigmoid(vote)
    tail = 0.70 * prob[:, :, -1] + 0.30 * prob[:, :, -3:].mean(2)

    def families(v):
        return v.reshape(n, 4, 3, *v.shape[2:]).mean(2)

    zmean = colors.mean(1)
    # Combinar dispersión entre redes y la escala individual sin dividir por raíz de 13.
    scale = np.sqrt((sizes**2).mean(1) + colors.var(1))
    wdate = (normalized(peaks) * AXIS).sum(-1)
    return dict(
        rgb=zmean,
        scale=scale,
        curve=prob.mean(1),
        deficit=d.mean(1),
        dspread=d.std(1),
        vote=families(tail),
        mass=families(p),
        direct=families(direct),
        expected=families(mean),
        distribution=dist.mean(1),
        width=np.sqrt(var.mean(1) + mean.var(1)),
        logit=vote[:, :, -1].mean(1),
        spread=direct.std(1),
        scatter=mean.std(1),
        crossStd=p.std(1),
        voteStd=tail.std(1),
        peak=wdate.mean(1),
        odds=odds[:, :, -4:].mean((1, 2)),
        noise=unc[:, :, -1].mean(1),
        timing=dates[:, :, -5:].mean(1),
        rgbFamilies=families(colors),
    )


@torch.inference_mode()
def infer(nets, x):
    outputs = []
    for i in range(0, len(x), 96):
        block = torch.as_tensor(x[i : i + 96], dtype=torch.float32)
        parts = []
        for m in nets:
            u = m(block)
            parts.append([u[j].numpy() for j in [0, 1, 2, 3, 4, 5, 7, 14, 15, 16]])
        outputs.append(decode([np.stack(z, axis=1) for z in zip(*parts)]))
    result = {j: np.concatenate([v[j] for v in outputs]) for j in outputs[0]}
    assert all(np.isfinite(v).all() for v in result.values())
    return result


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    x = np.load(dest / "x.npy")
    u = infer(load(), x)
    np.save(dest / "families.npy", u.pop("rgbFamilies"))
    np.savez(dest / "122.tmp.npz", **u)
    (dest / "122.tmp.npz").replace(dest / "122.npz")
    print("122", k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(process, NEW if "--final" in sys.argv else FIT + CAL + DEV))
