"""Repetición exacta de 74B y 75C. Cada grupo utiliza su propio almacén verificado."""

import sys
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import numpy as np
import torch
from capas66 import save, sha

from bancos76 import HOME, NEW  # isort: skip
import evaluar_c75
import filtro75
import predecir75
import referencia75
from bancos75 import HOME as OLD
from base74 import DEV, read
from ejecutar_c75 import unambiguous
from evaluar_b75 import GROUP, MAIN
from inferir75 import load
from politica_c75 import FROZEN, verify

PAST = (*referencia75.PRIOR, *MAIN, GROUP)
GROUPS = (*DEV, *PAST, *NEW)
CACHE = HOME / "antes"


@contextmanager
def redirect(g):
    assert g in GROUPS
    root = HOME if g in NEW else OLD
    with ExitStack() as s:
        for module in (referencia75, predecir75, filtro75):
            s.enter_context(patch.object(module, "CACHE", root / "referencia"))
        s.enter_context(patch.object(predecir75, "DEST", root / "perfiles"))
        s.enter_context(patch.object(filtro75, "HOME", root))
        s.enter_context(patch.object(evaluar_c75, "judge", unambiguous))
        yield root / "referencia" / (g + ".json")


def pack(groups):
    verify()
    torch.set_num_threads(2)
    CACHE.mkdir(exist_ok=True)
    models = load()
    for g in groups:
        with redirect(g) as f:
            if g in NEW:
                predecir75.main([g])
            target = CACHE / (g + ".json")
            if target.exists():
                read_group(g)
                continue
            rows = evaluar_c75.analyze(g, models)
            for r in rows:
                r["before"] = r.pop("new")
                r["reason"] = r.pop("why")
                r.pop("inverse", None)
                r.pop("secondary", None)
            save(target, dict(input=sha(f), policy=sha(FROZEN), rows=rows))
            print(g, len(rows), flush=True)


def read_group(g):
    with redirect(g) as f:
        d = read(CACHE / (g + ".json"))
        assert d["input"] == sha(f) and d["policy"] == sha(FROZEN)
        return d["rows"]


def sensors(g):
    with redirect(g) as f:
        ref = read(f)
        p = f.with_suffix(".npy")
        assert ref["digest"] == sha(p)
        x = np.load(p, allow_pickle=False)
        assert x.shape[1:] == (38, 13, 24) and np.isfinite(x).all()
        return x


if __name__ == "__main__":
    pack(sys.argv[1:] or (*DEV, *PAST))
