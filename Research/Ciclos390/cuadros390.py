"""Reutilizar solo cuadros y promedios decodificados del MP4 que se está leyendo."""

from contextlib import ExitStack, contextmanager
from functools import lru_cache
from unittest.mock import patch


@contextmanager
def reuse():
    import atlas80
    import lector71
    import local142
    import reposo69
    import textura71

    raw = reposo69.decode
    avg = textura71.windows

    @lru_cache(maxsize=1)
    def decode(path):
        return raw(path)

    @lru_cache(maxsize=1)
    def windows(path, start, before):
        return avg(path, {"start": start, "before": before})

    def getter(path, seg):
        return windows(path, seg["start"], seg["before"])

    with ExitStack() as stack:
        for m in (atlas80, local142, lector71, reposo69):
            assert m.decode is raw
            stack.enter_context(patch.object(m, "decode", decode))
        for m in (textura71, atlas80):
            assert m.windows is avg
            stack.enter_context(patch.object(m, "windows", getter))
        try:
            yield
        finally:
            decode.cache_clear()
            windows.cache_clear()


def capture(job):
    import capturar354

    from banco390 import ROOT

    capturar354.B = ROOT
    if (ROOT / "base" / (job[0].stem + ".json")).exists():
        return capturar354.process(("base", job))
    with reuse():
        return capturar354.process(("base", job))
