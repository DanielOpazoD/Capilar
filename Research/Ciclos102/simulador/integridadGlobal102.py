"""Independencia entre bancos por semilla, clave y vídeo. No lee dictámenes ni tiempos del lector."""

from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from integridad102 import C, history, read

HERE = Path(__file__).resolve().parent


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def audit(root, existing):
    stamp = read(root / "ready.json")
    for file, expected in stamp["sha256"].items():
        assert digest(root / file) == expected
    groups = ("reto",) if "role" in stamp else ("prueba", "testigo")
    rows = [r for group in groups for r in read(root / (group + ".json"))]
    keys = [r["key"] for r in rows]
    hashes = [r["sha"] for r in rows]
    seeds = {r["seed"] for r in rows}
    assert len(seeds) == stamp["hands"]
    assert (
        len(set(keys))
        == len(set(hashes))
        == len(rows)
        == stamp["videos"]
        == stamp["raw"]
    )
    for prior, current in zip(existing, (seeds, keys, hashes), strict=True):
        assert prior.isdisjoint(current)
        prior.update(current)
    light = C / "luz" / (root.name + ".npz")
    with np.load(light, allow_pickle=False) as data:
        assert data["keys"].tolist() == keys
        n = len(rows)
        assert data["d"].shape == data["canonical"].shape == (n, 38)
        assert data["rgb"].shape == data["rgbCanonical"].shape == (n, 38, 13, 3)
        assert data["rest"].shape == (n, 13, 3)
        valid = int(data["valid"].sum())
        with np.load(root / "referencia.npz", allow_pickle=False) as ref:
            assert ref["keys"].tolist() == keys
            np.testing.assert_array_equal(data["d"], ref["d"])
    with np.load(root / "perfiles.npz", allow_pickle=False) as f:
        assert f["rgb"].shape == (valid, 39, 15, 4)
    if groups == ("reto",):
        for r in rows:
            assert digest(root / "reto" / "clips" / (r["key"] + ".mp4")) == r["sha"]
        for name, expected in stamp["code"].items():
            assert digest(HERE.parent / "reto" / name) == expected
    return dict(
        hands=len(seeds),
        videos=len(rows),
        profiles=valid,
        stamp=digest(root / "ready.json"),
        canonicalArchive=digest(light),
        gloves=len({r["seed"] for r in rows if r["glove"]}),
    )


def main():
    if not __debug__:
        raise RuntimeError("No usar -O")
    prior = history()
    initial = list(map(len, prior))
    banks = {
        name: audit(C / name, prior)
        for name in (*map(str, range(102, 108)), "estres", "deriva")
    }
    delta = [len(s) - a for s, a in zip(prior, initial, strict=True)]
    assert delta == [480, 4320, 4320]
    result = dict(
        previousSeeds=initial[0],
        previousKeys=initial[1],
        previousHashes=initial[2],
        hands=delta[0],
        videos=delta[1],
        distinctHashes=delta[2],
        profiles=sum(x["profiles"] for x in banks.values()),
        gloves=sum(x["gloves"] for x in banks.values()),
        banks=banks,
    )
    (HERE / "IntegridadGlobal.json").write_text(json.dumps(result, indent=1) + "\n")
    print({k: v for k, v in result.items() if k != "banks"})


if __name__ == "__main__":
    main()
