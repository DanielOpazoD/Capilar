"""Reusar predicciones congeladas de 544 y 550 solo para calibración histórica."""

import json

import numpy as np
from contacto546 import GROUPS, HERE, Z
from decision550 import decide, inputs
from evaluar550 import replay, seal
from extraer545 import WORK as PREV
from relojes545 import Signals

from campos552 import SETS, WORK


def cache():
    assert seal() == json.loads((HERE / "Sello550.json").read_text())
    saved = set()
    cut = json.loads((HERE / "Ajuste550.json").read_text())["cut"]
    for group in ("ajuste", "examen", "replica", "ondas"):
        if group == "ajuste":
            rows = (
                Signals(PREV / "cal.npz").m[96 * 9 :]
                + Signals(PREV / "test.npz").m
                + Signals(PREV / "replica/test.npz").m
            )
            v = inputs(group, rows)
        else:
            q, v, _, _ = replay(group)
            rows = q.m
        src = np.load(Z / f"{group}544.npy")
        assert [r["seed"] for r in rows[::9]] == GROUPS[group]
        np.testing.assert_allclose(src[:, 0], v["old"], equal_nan=True)
        a = np.column_stack(
            (src, decide(v, cut), v["estimate"], v["score"], v["confidence"])
        )
        for seed, segment in zip(
            GROUPS[group], np.split(a, len(rows) // 9), strict=True
        ):
            if seed in SETS["ajuste"]:
                assert seed not in saved
                saved.add(seed)
                np.save(WORK / "base" / f"{seed}.npy", segment)
    assert saved == set(SETS["ajuste"][:256])
    print("Verificadas", len(saved))


if __name__ == "__main__":
    cache()
