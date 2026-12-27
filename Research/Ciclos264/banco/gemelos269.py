"""Aplicar el protocolo de divergencias exactas del 257 sobre manos nuevas."""

import sys
import time
from pathlib import Path
from unittest.mock import patch

import gemelos257 as twin
import pixeles257 as px

from generar import W, d, g, s

HOME = W.parent
HERE = Path(__file__).resolve().parent
EXTRA = HOME / "confirmacion"


def frames():
    px.cv.setNumThreads(1)
    tasks = []
    for root, name, groups in [
        (HOME, "173", s.SETS["173"]),
        (HOME, "deriva", {"reto": d.SEEDS}),
        (HOME, "estres", {"reto": g.SEEDS}),
        (EXTRA, "estres", {"reto": range(19400001, 19400049)}),
    ]:
        folder = root / "banco" / name
        (folder / "pixeles").mkdir(parents=True, exist_ok=True)
        for arm, seeds in groups.items():
            tasks.extend((name, folder, arm, seed) for seed in seeds)
    assert len(tasks) == 288 and len({t[3] for t in tasks}) == 288
    deadline = time.monotonic() + 7200
    count = 0
    while tasks:
        assert time.monotonic() < deadline
        for task in tasks.copy():
            name, folder, arm, seed = task
            src = folder / arm / f"{seed}.json"
            report = folder / "audit" / src.name
            if not src.exists() or (name == "estres" and not report.exists()):
                continue
            info = px.process(
                name,
                folder / arm,
                twin.get(src),
                twin.get(report) if name == "estres" else None,
            )
            twin.write(folder / "pixeles" / src.name, info)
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
        twin.save(main, "Gemelos269")
        twin.save(extra, "GemelosConfirmacion")
    twin.write(HERE / "Divergencias.json", {"primary": a, "confirmation": b})


if __name__ == "__main__":
    assert __debug__ and W == HERE.parents[2] / "build/ciclos264/banco"
    {"pixeles": frames, "comparar": compare}[sys.argv[1]]()
