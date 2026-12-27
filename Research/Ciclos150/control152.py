"""Controles mecánicos en el histórico 149, incluyendo el fallo de luz conocido."""

from bancos150 import ROOT, previous, read, write
from campo144 import profiles
from inferir152 import infer
from confirmar153 import sensors
from estres154 import intervene
from lector148 import screen
from bancos150 import policy148
import torch, numpy as np


def main():
    torch.set_num_threads(1)
    rows, x, *_ = profiles("estres")
    x = x.copy()
    x[:, :, :172] = 0
    change = np.array(read(previous.ROOT / "r149/Comun.json")["change"])
    y = np.array([r["T"] is not None for r in rows])
    ids = np.array([r["key"] for r in rows])
    results = {}
    for k in ["original", "plus", "minus"]:
        v = intervene(x, change, k)
        a, m, f, o = screen(v, policy148())
        z = infer(v, False, False)
        peak, unc, conf = sensors(z)
        if k == "original":
            base = z
        worst = np.max(abs(z["vote"] - base["vote"]), axis=(0, 2))
        assert max(worst[2:]) < 0.0001
        report = {}
        for method, test in dict(
            original=a,
            weak=a & ((conf[:, 2:].max(1) > 0) | (peak[:, 2:].min(1) <= 0.1)),
            strict=a & (conf[:, 2:].min(1) > 0) & (peak[:, 2:].mean(1) <= 0.1),
        ).items():
            report[method] = dict(
                valid=int((test & y).sum()), false=ids[test & ~y].tolist()
            )
        results[k] = dict(maxLogit=worst.tolist(), gates=report)
        print(k, report, flush=True)
    write(ROOT / "r152/Control.json", results)


if __name__ == "__main__":
    main()
