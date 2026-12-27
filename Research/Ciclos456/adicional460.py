"""Tercera partición prospectiva, después del examen y la réplica de 460."""

import banco460
import sys

TAG = "extra"
banco460.GROUPS[TAG] = range(31022001, 31022017)

if __name__ == "__main__":
    if sys.argv[1] == "medir":
        from evaluar442 import worker_init
        import preparar460

        worker_init()
        preparar460.prepare(TAG)
    elif sys.argv[1] == "registro":
        import cv2 as cv
        from mapa459 import compute
        from concurrent.futures import ProcessPoolExecutor
        from datos458 import WORK
        import json

        cv.setNumThreads(1)
        keys = [
            r["key"] for seed in banco460.GROUPS[TAG] for r in banco460.validate(seed)
        ]
        with ProcessPoolExecutor(4) as pool:
            reg = dict(
                zip(
                    keys,
                    pool.map(compute, [banco460.ROOT] * len(keys), keys),
                    strict=True,
                )
            )
        assert len(reg) == 144
        (WORK / "rastreo460extra.json").write_text(json.dumps(reg, allow_nan=False))
    elif sys.argv[1] == "optica":
        import optica460

        optica460.extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco460.main()
