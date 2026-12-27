"""Independencia entre bancos por semilla, clave y vídeo. No lee dictámenes ni tiempos del lector."""

from hashlib import sha256
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from integridad144 import C, history, read

HERE = Path(__file__).resolve().parent


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def audit(root, existing, twins):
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
        == len(set(hashes)) + sum(t["bank"] == root.name for t in twins)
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
        availability = data["valid"]
        assert availability.shape == (n,) and availability.dtype == bool
        valid = int(availability.sum())
        for name in ("d", "canonical", "rgb", "rgbCanonical", "rest"):
            assert np.isfinite(data[name]).all()
        for name in ("d", "rgb"):
            assert not data[name][~availability].any()
    assert set(keys) == {p.stem for p in (root / "raw").glob("*.npz")}
    # Comprobar la correspondencia entre filas del lector y del simulador
    # sin abrir los registros de decisiones ni predicciones.
    with np.load(root / "perfiles.npz", allow_pickle=False) as compact:
        rgb = compact["rgb"]
        assert rgb.shape == (valid, 39, 15, 4)
        assert all(
            np.isfinite(compact[k]).all() and compact[k].shape[0] == valid
            for k in ("x", "v", "rgb")
        )
    i = 0
    for r, present in zip(rows, availability, strict=True):
        with np.load(root / "raw" / (r["key"] + ".npz"), allow_pickle=False) as raw:
            assert raw["digest"].item() == r["sha"]
            assert present == (float(raw["start"]) != -1)
            assert raw["x"].shape == ((39, 150, 4) if present else (0,))
            if present:
                x = raw["x"].astype("f")
                # Las 13 dianas interiores se conservan directamente. Las
                # dos últimas medidas agregan halo y falange por separado.
                np.testing.assert_array_equal(rgb[i, :, :13], x[:, :13])
                for j, region in [(13, slice(127, 135)), (14, slice(135, 150))]:
                    np.testing.assert_array_equal(
                        rgb[i, :, j], x[:, region].mean(1).astype("e")
                    )
                i += 1
    assert i == valid
    with np.load(light, allow_pickle=False) as data:
        with np.load(root / "referencia.npz", allow_pickle=False) as ref:
            assert ref["keys"].tolist() == keys
            np.testing.assert_array_equal(data["d"], ref["d"])
    if groups == ("reto",):
        assert stamp == read(
            HERE.parent
            / "reto"
            / ("SelloDeriva.json" if root.name == "deriva" else "Sello.json")
        )
        if root.name == "deriva":
            assert digest(light) == stamp["color"]
        else:
            for name, expected in stamp["source90"].items():
                assert digest(HERE.parents[1] / "Ciclos90" / "reto" / name) == expected
        for r in rows:
            assert digest(root / "reto" / "clips" / (r["key"] + ".mp4")) == r["sha"]
        for name, expected in stamp["code"].items():
            assert digest(HERE.parent / "reto" / name) == expected
    return dict(
        hands=len(seeds),
        videos=len(rows),
        profiles=valid,
        alignedSensors=i,
        compactArchive=digest(root / "perfiles.npz"),
        stamp=digest(root / "ready.json"),
        canonicalArchive=digest(light),
        gloves=len({r["seed"] for r in rows if r["glove"]}),
    )


def main():
    if not __debug__:
        raise RuntimeError("No usar -O")
    twins = json.loads(
        subprocess.check_output(
            [
                "bash",
                "-ec",
                '. ./entorno.sh; "$1" -B gemelos144.py',
                "gemelos",
                sys.executable,
            ],
            cwd=HERE.parent / "reto",
        )
    )
    prior = history()
    initial = list(map(len, prior))
    banks = {
        name: audit(C / name, prior, twins)
        for name in (*map(str, (149,)), "estres", "deriva")
    }
    delta = [len(s) - a for s, a in zip(prior, initial, strict=True)]
    assert delta == [240, 1920, 1920 - len(twins)]
    result = dict(
        previousSeeds=initial[0],
        previousKeys=initial[1],
        previousHashes=initial[2],
        hands=delta[0],
        videos=delta[1],
        distinctHashes=delta[2],
        byteIdenticalPairs=twins,
        profiles=sum(x["profiles"] for x in banks.values()),
        gloves=sum(x["gloves"] for x in banks.values()),
        banks=banks,
    )
    (HERE / "IntegridadGlobal.json").write_text(json.dumps(result, indent=1) + "\n")
    print({k: v for k, v in result.items() if k != "banks"})


if __name__ == "__main__":
    main()
