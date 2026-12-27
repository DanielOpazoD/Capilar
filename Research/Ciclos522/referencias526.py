import numpy as np
from rutas526 import HERE, WORK

s = sorted((WORK.parent / "ciclos516/banco526/zonas").glob("*.npz"))
assert len(s) == 72
out = {
    k: np.stack([np.load(p, allow_pickle=False)[k] for p in s])
    for k in ["weights", "llega", "detenida"]
}
np.savez_compressed(
    HERE / "Zonas526.npz", seed=np.array([int(p.stem) for p in s]), **out
)
