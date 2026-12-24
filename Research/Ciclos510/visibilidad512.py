"""Identidad de las celdas del pulpejo que persisten en la ventana de confirmación."""

import numpy as np


def assess(x):
    if x.shape != (19, 372) or not np.isfinite(x).all():
        raise ValueError("Matriz de tejido inválida")
    v = x[8:, 251:364:4] > 0.5
    common = v.all(0)
    area = common[:25].reshape(5, 5)
    central = int(area[1:4, 1:4].sum())
    flanks = min(int(a.sum()) for a in (area[:2], area[-2:], area[:, :2], area[:, -2:]))
    refs = int(common[25:].sum())
    count = int(area.sum())
    return dict(
        cells=count,
        inner=central,
        flank=flanks,
        refs=refs,
        complete=bool(common.all()),
        supported=bool(count >= 15 and central >= 5 and flanks >= 4 and refs >= 2),
        changes=int((v[1:] != v[:-1]).sum()),
    )
