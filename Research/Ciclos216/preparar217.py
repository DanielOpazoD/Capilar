from rutas216 import A, DEV, T
from inferir216 import infer
from datos186 import transform
import numpy as np
import torch

if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            out = T / f"pred{k}.npz"
            z = infer(transform(f["x"]))
            np.savez(out, keys=f["keys"], z=z)
            print(k, z.shape, flush=True)
