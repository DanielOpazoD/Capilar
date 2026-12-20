"""Calidad técnica del perfil registrado. No constituye un T90."""

import numpy as np


def quality(sat):
    # 127 localizaciones, 38 ventanas. Sólo promedios de zonas seguidas.
    near = sat[:, :5, :, 0].mean(1)
    clipped = sat[:, :5, :, 1].mean(1)
    bottom = sat[:, :5, :, 2].mean(1)
    at_risk = near.max(1) >= 0.1
    severe = (clipped >= 0.25).sum(1) >= 2
    return near, clipped, bottom, at_risk, severe
