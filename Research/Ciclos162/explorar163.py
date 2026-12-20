from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import time, json, sys
from anatomia163 import inspect

CACHE = Path(__file__).resolve().parents[2] / "build/ciclos162"


def find(bank, key):
    dest = CACHE / "bordes" / bank / (key + ".json")
    return json.loads(dest.read_text()) if dest.is_file() else None


def test(item):
    import torch, cv2

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    bank, p = item
    dest = CACHE / "bordes" / bank / (p.stem + ".json")
    dest.parent.mkdir(exist_ok=True, parents=True)
    if not dest.exists():
        if not p.is_file():
            raise FileNotFoundError(p)
        try:
            result = inspect(p)
        except ValueError as e:
            raise ValueError(f"{p.name} ({bank}) {e}") from e
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, allow_nan=False))
        tmp.replace(dest)
    return 1


def jobs():
    for k in ("deriva", "estres", "167", "rgb0"):
        root = CACHE / k if k != "rgb0" else CACHE / "codec/rgb0"
        for p in (root / "raw").glob("*.npz"):
            if p.name.endswith(".tmp.npz"):
                continue
            path = (
                root / (p.stem + ".mp4")
                if k == "rgb0"
                else next(root.glob("*/clips/" + p.stem + ".mp4"))
            )
            if not (CACHE / "bordes" / k / (p.stem + ".json")).is_file():
                yield k, path


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        while True:
            pending = list(jobs())
            if not pending:
                count = len(list((CACHE / "bordes").glob("*/*.json")))
                if count == 2112:
                    break
                time.sleep(6)
                continue
            for j, v in enumerate(pool.map(test, pending), 1):
                if j % 100 == 0 or j == len(pending):
                    print(j, len(pending), flush=True)
