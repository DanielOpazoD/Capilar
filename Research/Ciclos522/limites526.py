"""Exploración posterior. Distinguir confianza absoluta de pesos normalizados."""

from collections import Counter
import json
import numpy as np
import torch
from rutas526 import HERE
from datos512 import feature
from train525 import spatial
from inferir525 import load
from metricas526 import type_error


@torch.inference_mode()
def stress(x):
    scores = []
    for j in range(0, len(x), 48):
        raw = x[j : j + 48]
        glare = raw.copy()
        a = glare[:, :, 248:348].reshape(len(raw), 19, 25, 4)
        a[:, 12:16, :, :3] += np.array([0.043, 0.056, 0.052])
        z = torch.from_numpy(feature(np.concatenate((raw, glare))))
        m = spatial(z)[1].squeeze(-1)
        q = torch.stack(
            [
                load(k).pool(z)[3].softmax(-1)[..., 0]
                for k in (4, 5, 6, 7, 12, 13, 14, 15)
            ]
        ).mean(0)
        trust = (m * q)[:, 12:16].sum(-1).mean(1)
        scores.append(trust.reshape(2, len(raw)).T.numpy())
    v = np.concatenate(scores)
    return dict(
        visible=len(v),
        original=float(np.median(v[:, 0])),
        degraded=float(np.median(v[:, 1])),
        underTen=int((v[:, 1] < 10).sum()),
        decreased=int((v[:, 1] < v[:, 0]).sum()),
    )


def main():
    torch.set_num_threads(1)
    rows = list(
        map(json.loads, (HERE / "Evaluacion526.jsonl").read_text().splitlines())
    )
    with np.load(HERE / "Entradas526.npz", allow_pickle=False) as z:
        x = z["x"]
        assert [r["key"] for r in rows] == [
            r["key"] for r in json.loads(z["meta"].item())
        ]
    out = dict(
        stress=stress(x[[r["valid"] == 1 for r in rows]]),
        reasons=dict(Counter(r["reason526"] for r in rows if r["T"] and not r["526"])),
    )
    out["changes"] = [
        dict(
            seed=r["seed"],
            crf=r["crf"],
            T=r["T"],
            case=r["case"],
            output=r["526"],
            error=type_error(r, "526"),
        )
        for r in rows
        if r["526"] != r["496"]
    ]
    out["byCodec"] = {}
    for crf in [0, 18, 28]:
        s = [r for r in rows if r["crf"] == crf]
        out["byCodec"][crf] = {
            k: dict(
                answer=sum(bool(r["T"] and r[k]) for r in s),
                correct=sum(bool(r[k]) and type_error(r, k) is None for r in s),
                control=sum(bool(r[k]) and not r["T"] for r in s),
                alarm=sum(type_error(r, k) == "alarma" for r in s),
            )
            for k in ("496", "526")
        }
    (HERE / "Limites526.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
