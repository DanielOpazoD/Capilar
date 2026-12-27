"""Series por familia. Las referencias se guardan aparte de la entrada del lector."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from observacion570 import features as old

from banco576 import BLOCKS, family
from observacion576 import WORK, features


def make(seed, mode):
    rows = []
    for kind, d, level, z, q, g in family(
        seed, shift=mode in ("adverso", "desarrollo")
    ):
        x = features(z, q, g)
        np.testing.assert_allclose(x[:81], old(z[:101], q[:101], g[:101]), atol=1e-6)
        assert (d > 0) == (level[80] >= 0.90)
        rows.append(
            (
                x,
                {
                    "id": f"{seed}.{len(rows)}",
                    "grupo": seed,
                    "caso": kind,
                    "verdad": d or None,
                    "reposo": bool((seed // 8) % 2),
                },
            )
        )
    return rows


def generate(name):
    start, n = (5768000, 320) if name == "desarrollo" else BLOCKS[name]
    assert name in ("calibra", "examen", "adverso", "desarrollo")
    with ProcessPoolExecutor(4) as pool:
        batches = pool.map(make, range(start, start + n), [name] * n, chunksize=8)
        x, rows = zip(*(p for batch in batches for p in batch))
    full = np.stack(x)
    np.savez(WORK / f"{name}_x.npz", x=full[:, :81], largo=full)
    (WORK / f"{name}_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        generate(name)
