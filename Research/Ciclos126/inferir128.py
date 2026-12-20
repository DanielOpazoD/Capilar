"""Evaluación de las doce réplicas sin etiquetas. La admisión nunca lee 'time'."""

import numpy as np
import torch, sys
from concurrent.futures import ProcessPoolExecutor
from bancos126 import folder, source, PAST, NEW
from pesos128 import load
from inferir122 import decode, normalized
from evidencia108 import sigmoid, AXIS


def reduce(out):
    logits, kin, retro = out[-3:]
    z = decode(out[:-3])
    sample = normalized(out[9])[:, :, :38].sum(2)
    np.testing.assert_allclose(sample, sigmoid(logits), atol=2.0e-6, rtol=2.0e-6)
    pdf = normalized(out[9][:, :, :38])
    conditional = (pdf * AXIS).sum(2)
    refined = (normalized(retro) * AXIS).sum(2)
    local = (normalized(out[5]) * AXIS).sum(2)
    soft = pdf.mean(1)
    modal = AXIS[soft.argmax(1)]

    def families(v):
        return v.reshape(len(v), 4, 3, *v.shape[2:]).mean(2)

    z.pop("rgbFamilies")
    z.update(
        exists=families(logits),
        kinetics=kin.mean(1),
        kinStd=kin.std(1),
        condition=families(conditional),
        local=families(local),
        refined=families(refined),
        modal=modal,
        peakMass=soft.max(1),
        conditionalPDF=soft,
        dateStd=out[3][:, :, -1].std(1),
    )
    return z


@torch.inference_mode()
def infer(nets, x):
    outputs = []
    for i in range(0, len(x), 96):
        chunk = torch.as_tensor(x[i : i + 96], dtype=torch.float32)
        rows = []
        for m in nets:
            v = m(chunk)
            rows.append(
                [v[j].numpy() for j in [0, 1, 2, 3, 4, 5, 7, 14, 15, 16, 17, 18, 19]]
            )
        outputs.append(reduce([np.stack(v, 1) for v in zip(*rows)]))
    result = {k: np.concatenate([v[k] for v in outputs]) for k in outputs[0]}
    assert all(np.isfinite(v).all() for v in result.values())
    return result


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(exist_ok=True, parents=True)
    x = np.load(source(k) / "x.npy")
    u = infer(load(), x)
    np.savez(dest / "128.tmp.npz", **u)
    (dest / "128.tmp.npz").replace(dest / "128.npz")
    print("128", k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(process, NEW if "--final" in sys.argv else PAST))
