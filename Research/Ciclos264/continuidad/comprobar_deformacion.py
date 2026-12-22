from pathlib import Path
from resumen import score
import numpy as np
import json, sys

folder = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    np.savez_compressed(folder / "Deformacion.npz", experiment=np.load(sys.argv[1]))
data = np.load(folder / "Deformacion.npz")["experiment"]
assert data.shape == (16, 4, 121, 3)
mask = np.zeros((4, 121))
mask[1:3, 48:57] = 1
mask[3, 48:] = 1
assert np.all(data[..., 0] == mask[None]) and np.all(
    (data[..., 1:] >= 0) | np.isnan(data[..., 1:])
)
result = score(data[..., [0, 1, 1, 2]])
for group in result.values():
    group["recent"] = group.pop("anchors")
    group["anchors"] = group.pop("direct")
    del group["bridge"]
dest = folder / "Deformacion.json"
if not dest.exists():
    dest.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
assert json.loads(dest.read_text()) == result
print(result["total"])
