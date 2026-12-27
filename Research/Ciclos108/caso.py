"""Ilustración posterior a la prueba. Aislar el falso heredado del 85."""

from campo108 import CACHE, ROOT, read, write
from motor108 import fixed, predict, dataset
from evidencia108 import sigmoid, AXIS
import shutil
import numpy as np
import torch


def main():
    torch.set_num_threads(1)
    root = ROOT / "r113"
    report = read(root / "Deriva.json")
    assert report["winner"] == 110
    (key,) = report["globalStats"]["newOrigin"]
    base = read(root / "LecturasDeriva.json")
    seed = next(r["seed"] for r in base if r["key"] == key)
    case = sorted(
        [r for r in base if r["seed"] == seed and r["T"] is None],
        key=lambda r: r["slot"],
    )
    assert len(case) == 2 and case[1]["key"] == key and case[0]["event"] is None
    bank = CACHE / "deriva" / "reto"
    meta = read(bank / f"{seed}.json")[3]
    assert case[0]["onset"] == case[1]["onset"]
    times = AXIS + 0.125 + case[0]["onset"] - case[0]["start"]
    change = meta["firstDifference82"] / meta["fps"] - meta["start"]
    _, a = dataset("deriva")
    x = a.x[[r["idx"] for r in case]]
    out = predict(fixed(110)[0], x)
    s = sigmoid(out[0])
    z = s.mean(1)
    before = times <= change
    prefixMax = float(abs(z[0, before] - z[1, before]).max())
    clips = []
    for i, r in enumerate(case):
        name = f"r113/testigo{i}.mp4"
        shutil.copyfile(bank / "clips" / (r["key"] + ".mp4"), ROOT / name)
        lo, hi = np.percentile(s[i], [10, 90], axis=0)
        readings = [
            dict(value=(r[j] or {}).get("t90"), state="false" if r[j] else "silence")
            for j in ["base", "event"]
        ]
        clips.append(
            dict(
                file=name,
                key=r["key"],
                ref=None,
                zero=r["start"],
                readings=readings,
                title=["Luz original", "Deriva cromática"][i],
                glove=r["glove"],
                seed=seed,
                trace=dict(
                    end=times.tolist(),
                    p=z[i].tolist(),
                    d=out[1][i].mean(0).tolist(),
                    lo=lo.tolist(),
                    hi=hi.tolist(),
                ),
            )
        )
    report = dict(
        seed=seed,
        firstDifferent=change,
        drift=meta["artifactStart82"],
        prefixMax=prefixMax,
        final=z[:, -1].tolist(),
        clips=clips,
    )
    write(root / "Ejemplo.json", report)
    print(change, prefixMax, report["final"])


if __name__ == "__main__":
    main()
