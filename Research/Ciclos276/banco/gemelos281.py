"""Aplicar el protocolo de divergencias exactas del 257 sobre manos nuevas."""

import sys
import time
from pathlib import Path
from unittest.mock import patch

import compresion269 as codec
import gemelos257 as twin
import pixeles257 as px

from generar import W, d, g, s

HOME = W.parent
HERE = Path(__file__).resolve().parent
EXTRA = HOME / "confirmacion"


def frames():
    codec.SIM.pool_init()
    codec.SRC.SETS = s.SETS["173"]
    g.setup()
    px.cv.setNumThreads(1)
    tasks = []
    for root, name, groups in [
        (HOME, "173", s.SETS["173"]),
        (HOME, "deriva", {"reto": d.SEEDS}),
        (HOME, "estres", {"reto": g.SEEDS}),
        (EXTRA, "estres", {"reto": range(21400001, 21400049)}),
    ]:
        folder = root / "banco" / name
        (folder / "pixeles").mkdir(parents=True, exist_ok=True)
        for arm, seeds in groups.items():
            tasks.extend((name, folder, arm, seed, seeds) for seed in seeds)
    assert len(tasks) == 288 and len({t[3] for t in tasks}) == 288
    deadline = time.monotonic() + 7200
    count = 0
    while tasks:
        assert time.monotonic() < deadline
        # Dar prioridad a los perfiles cuando termine el primer generador.
        drift = W / "deriva"
        if (drift / "ready.json").exists() and not (HOME / "previoderiva.npz").exists():
            time.sleep(3)
            continue
        for task in tasks.copy():
            name, folder, arm, seed, seeds = task
            src = folder / arm / f"{seed}.json"
            report = folder / "audit" / src.name
            if not src.exists() or (name == "estres" and not report.exists()):
                continue
            rows = twin.get(src)
            info = px.process(
                name,
                folder / arm,
                rows,
                twin.get(report) if name == "estres" else None,
            )
            twin.write(folder / "pixeles" / src.name, info)
            # Un único proceso revisa los píxeles y repite la codificación.
            # El nombre rgb269 conserva la lectura del protocolo anterior.
            out = folder / "rgb269" / src.name
            out.parent.mkdir(exist_ok=True)
            if not out.exists():
                checks = []
                with patch.object(g, "SEEDS", seeds):
                    for i, image in enumerate(info):
                        r = rows[2 * i]
                        if image["frame"] / 30 - r["start"] > r["T"] + 1e-8:
                            checks.append(
                                codec.render(folder, arm, seed, 2 * i, rows, image)
                            )
                twin.write(out, checks)
            count += len(info)
            tasks.remove(task)
        print(count, len(tasks), flush=True)
        if tasks:
            time.sleep(8)
    assert count == 864


def compare():
    main, a = twin.study(HOME, twin.WIDTH, 672)
    extra, b = twin.study(EXTRA, ["estres"], 192)
    with patch.object(twin, "HERE", HERE):
        twin.save(main, "Gemelos281")
        twin.save(extra, "GemelosConfirmacion")
    twin.write(HERE / "Divergencias.json", {"primary": a, "confirmation": b})


if __name__ == "__main__":
    assert __debug__ and W == HERE.parents[2] / "build/ciclos276/banco"
    {"pixeles": frames, "comparar": compare}[sys.argv[1]]()
