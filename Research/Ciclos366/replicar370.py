"""Confirmación posterior en otra carpeta. Los módulos sellados en disco se conservan."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

from banco366 import B

ROOT = B / "repeticion"
GROUPS = {
    "examen": range(28701001, 28701011),
    "replica": range(28702001, 28702011),
    "estres": range(28704001, 28704101),
}


def renderer():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = ROOT
    s.init()


def extract():
    import capturar354

    capturar354.B = ROOT
    capturar354.init()


def activate():
    import banco366

    banco366.B = ROOT
    banco366.SETS = GROUPS


if __name__ == "__main__":
    for folder in ("clips", "meta", "base", "fotos"):
        (ROOT / folder).mkdir(exist_ok=True, parents=True)
    mode = sys.argv[1]
    if mode == "render":
        import escenas366 as s

        with ProcessPoolExecutor(4, initializer=renderer) as pool:
            for tag, seeds in GROUPS.items():
                fn = s.factorial362.create if tag == "estres" else s.banco354.make
                for k in pool.map(fn, seeds):
                    print(k, flush=True)
    elif mode == "capture":
        import capturar354
        import serie342

        serie342.B = ROOT
        serie342.SETS = GROUPS
        with ProcessPoolExecutor(12, initializer=extract) as pool:
            for tag in GROUPS:
                jobs = [
                    pool.submit(capturar354.process, (m, x))
                    for x in serie342.jobs(tag)
                    for m in ("fotos", "base")
                ]
                for i, f in enumerate(as_completed(jobs)):
                    f.result()
                    if i % 60 == 0:
                        print(tag, i, flush=True)
    elif mode == "profiles":
        activate()
        import banco360
        import observabilidad360 as o
        import torch

        from intermedio368 import process

        torch.set_num_threads(1)
        banco360.SETS = GROUPS
        o.B = ROOT
        with ProcessPoolExecutor(2, initializer=o.init) as pool:
            for tag in GROUPS:
                q = dict(pool.map(o.extract, o.jobs(tag)))
                (ROOT / f"calidad_{tag}.json").write_text(
                    json.dumps(q, allow_nan=False)
                )
                process(tag)
                print(tag, "ok", flush=True)
    else:
        raise ValueError(mode)
