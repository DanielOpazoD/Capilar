"""Adaptador para la extracción por lotes. Identificadores opacos y metadatos constantes."""

import json
from concurrent.futures import ProcessPoolExecutor

from simulador338 import CLIPS, SEEDS, B

CACHE = B / "preparacion/banco"
BANK = CACHE / "estres"


def init():
    import capturar82
    import cv2
    import explorar168
    import torch

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    explorar168.CACHE = CACHE
    capturar82.HOME = BANK


def extract(item):
    import capturar82
    import explorar168

    capturar82.process(item)
    return explorar168.test(("estres", item[0]))


def main():
    import preparar as prep
    import previo239 as prev

    rows = json.loads((B / "manifiesto.json").read_text())
    assert len(rows) == len({r["key"] for r in rows}) == 850
    (BANK / "raw").mkdir(exist_ok=True, parents=True)
    (BANK / "reto").mkdir(exist_ok=True)
    link = BANK / "reto/clips"
    if not link.exists():
        link.symlink_to(CLIPS, target_is_directory=True)
    assert link.resolve() == CLIPS
    blind = []
    for seed in SEEDS:
        group = [r for r in rows if r["seed"] == seed]
        assert len(group) == 17
        batch = [
            {
                "key": r["key"],
                "seed": seed,
                "index82": j,
                "slot": j,
                "sha": r["sha"],
                "T": None,
                "start": 0.0,
                "glove": False,
                "camera81": 0,
                "mode": "captura",
                "tissue81": 1.0,
            }
            for j, r in enumerate(group)
        ]
        prep.write(BANK / "reto" / f"{seed}.json", batch)
        blind.extend(batch)
    with ProcessPoolExecutor(8, initializer=init) as pool:
        for i, ok in enumerate(
            pool.map(extract, [(CLIPS / (r["key"] + ".mp4"), r["sha"]) for r in blind]),
            1,
        ):
            assert ok == 1
            if i % 50 == 0:
                print("Observaciones", i, flush=True)
    prep.W = CACHE
    prep.ARMS = {"estres": {"reto": SEEDS}}
    prep.write(BANK / "reto.json", blind)
    prep.write(
        BANK / "ready.json",
        {
            "videos": len(blind),
            "hands": len(SEEDS),
            "sha256": {"reto.json": prep.digest(BANK / "reto.json")},
        },
    )

    def verify(k):
        assert k == "estres" and prep.read(BANK / "reto.json") == blind
        for d, suffix in [("estres/raw", "npz"), ("bordes/estres", "json")]:
            assert {p.stem for p in (CACHE / d).glob("*." + suffix)} == {
                r["key"] for r in blind
            }

    prep.seal = verify
    prep.one_thread()
    prep.prepare("estres")
    prev.W = CACHE.parent
    prev.prepare("estres")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Habilitar aserciones")
    main()
