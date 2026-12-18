"""Nueva réplica ciega de la protección contra error de retirada."""

import time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

from banco63 import pool_init

import banco67 as b

IDS = range(2407001, 2407161)


def work(seed):
    original = b.config

    def camera(name, i):
        return original("camara" if (i // 4) % 2 else "ajuste", i)

    with patch.object(b, "config", camera):
        return b.work(("replica", seed))


def main():
    dst = b.ROOT / "replica"
    (dst / "clips").mkdir(exist_ok=True, parents=True)
    first = time.monotonic()
    with ProcessPoolExecutor(14, initializer=pool_init) as jobs:
        for j, i in enumerate(jobs.map(work, [s for s in IDS if not (dst / f"{s}.json").exists()])):
            if (j + 1) % 16 == 0:
                print("réplica", j + 1, round(time.monotonic() - first, 2), flush=True)
    with patch.dict(b.SETS, replica=(IDS.start, len(IDS))):
        b.collect("replica")


if __name__ == "__main__":
    main()
