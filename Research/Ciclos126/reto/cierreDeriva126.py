"""Comprobar intervenciones, reconstruir la luz canónica y cerrar el reto de deriva."""

from collections import Counter
from unittest.mock import patch
import numpy as np
from deriva126 import FOLDER, ROOT, HERE, SEEDS, read, digest, atomic, series, src
import luz126
import reconstruir126


def plan(bank):
    assert bank == "deriva"
    return ROOT, {"reto": SEEDS}


def scene(bank, arm, seed):
    assert bank == "deriva" and arm == "reto"
    return list(series(arm, seed)), read(FOLDER / f"{seed}.json")


def main():
    if not __debug__:
        raise RuntimeError("No usar -O")
    src.sim.pool_init()
    rows = [r for s in SEEDS for r in read(FOLDER / f"{s}.json")]
    keys = [r["key"] for r in rows]
    assert len(rows) == len(set(keys)) == len({r["sha"] for r in rows}) == 192
    assert (
        set(keys)
        == {p.stem for p in (FOLDER / "clips").glob("*.mp4")}
        == {p.stem for p in (ROOT / "raw").glob("*.npz")}
    )
    cells = Counter(
        (
            r["camera81"],
            r["source126"],
            int(np.searchsorted([6, 8], r["T"], side="right")),
        )
        for r in rows[::4]
    )
    assert len(cells) == 12 and set(cells.values()) == {4}
    for i, r in enumerate(rows):
        assert (r["seed"], r["index82"]) == (SEEDS[i // 4], i % 4)
        assert digest(FOLDER / "clips" / (r["key"] + ".mp4")) == r["sha"]
        if i % 4 >= 2:
            assert r["firstDifference82"] >= r["protectedFrames82"]
            assert r["artifactStart82"] == rows[i ^ 1]["artifactStart82"]
            assert r["artifactDuration82"] == rows[i ^ 1]["artifactDuration82"]
            assert r["artifactStrength82"] == rows[i ^ 1]["artifactStrength82"]
        if i % 2:
            assert r["firstPerfusionDifference126"] >= r["fork"]
    # Recalcular desde la escena, sin consultar el perfil ni las decisiones.
    with (
        patch.object(reconstruir126, "scene", scene),
        patch.object(reconstruir126, "plan", plan),
    ):
        raw = reconstruir126.reconstruct("deriva")
    with patch.object(luz126, "scene", scene), patch.object(luz126, "plan", plan):
        parts = [luz126.one(("deriva", "reto", seed)) for seed in SEEDS]
        reference = ROOT / "referencia.npz"
        if not reference.exists():
            tmp = ROOT / "reference.part.npz"
            np.savez(tmp, keys=keys, d=np.concatenate([p["d"] for p in parts]))
            tmp.replace(reference)
        luz126.OUT.mkdir(exist_ok=True, parents=True)
        assert luz126.merge("deriva", parts) == len(rows)
    light = luz126.OUT / "deriva.npz"
    with np.load(light, allow_pickle=False) as f:
        for key, value in raw.items():
            np.testing.assert_array_equal(f[key], value)

    def invisible(r, key):
        return int(r[key] >= round(30 * r["start"]) + 301)

    info = dict(
        hands=48,
        videos=len(rows),
        cells=len(cells),
        perCell=4,
        gloves=sum(r["glove"] for r in rows[::4]),
        invisibleTint=sum(
            invisible(r, "firstDifference82") for r in rows if r["index82"] >= 2
        ),
        invisiblePerfusion=sum(
            invisible(r, "firstPerfusionDifference126")
            for r in rows
            if r["index82"] % 2
        ),
    )
    atomic(ROOT / "reto.json", rows)
    atomic(ROOT / "intervencion.json", info)
    stamp = dict(
        group="reto",
        hands=len(SEEDS),
        videos=len(rows),
        raw=len(keys),
        role="deriva",
        sha256={
            f: digest(ROOT / f)
            for f in ("referencia.npz", "reto.json", "intervencion.json")
        },
        code={
            f: digest(HERE / f)
            for f in (
                "Deriva.md",
                "deriva126.py",
                "cierreDeriva126.py",
                "luz126.py",
                "reconstruir126.py",
            )
        },
        color=digest(light),
    )
    atomic(ROOT / "ready.json", stamp)
    atomic(HERE / "SelloDeriva.json", stamp)
    print("READY", info)


if __name__ == "__main__":
    main()
