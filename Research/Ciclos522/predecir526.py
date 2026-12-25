from rutas526 import WORK, HERE
import json
import torch
import numpy as np
from evidencia495 import write


def main():
    import inferir512, inferir517, inferir525
    from observar490 import wait

    torch.set_num_threads(1)
    x = np.load(WORK / "hist.npy", allow_pickle=False)
    rr = json.loads((WORK / "hist.json").read_text())
    for k, m in [("seq", inferir512), ("geo", inferir517), ("red", inferir525)]:
        if k == "red":
            wait(HERE / "nube/Nube.json")
        pred = m.predict(x)
        for row, a in zip(rr, pred, strict=True):
            row[k] = a
        print(k, len(rr), flush=True)
    write(WORK / "dev.json", rr)


if __name__ == "__main__":
    main()
