"""Auditoría de los artefactos y repetición íntegra de la primera mano, sin imágenes privadas."""

import json
import sys

import numpy as np

from archivo556 import clip, clip_base, prior
from campos552 import HERE, SETS
from decision556 import decide
from evaluar556 import read
from matrices552 import read as source
from matrices552 import times
from nivel552 import trace
from politica556 import MODES, digest, run, verify


def verify_history():
    """Se conservan los manifiestos originales de los dos experimentos."""
    from hashlib import sha256

    early = HERE / "Previos556"

    def checked(name, edits):
        old = json.loads((early / name).read_text())
        for k, expected in edits.items():
            assert old[k] == expected
            old[k] = digest(HERE / k)
        assert old == json.loads((HERE / name).read_text())

    cli = (
        (HERE / "lector556.py")
        .read_bytes()
        .replace(b"np.asarray([duration])", b"[duration]")
    )
    simulator = (HERE / "banco556.py").read_bytes().replace(b"design = b.design\n", b"")
    prior = digest(early / "Sello556.json")
    checked("Sello556.json", {"lector556.py": sha256(cli).hexdigest()})
    checked(
        "SelloR556.json",
        {"Sello556.json": prior, "banco556.py": sha256(simulator).hexdigest()},
    )
    a = json.loads((early / "Registro556.json").read_text())
    assert a["sello"] == prior
    a["sello"] = digest(HERE / "Sello556.json")
    assert a == json.loads((HERE / "Registro556.json").read_text())
    print(
        "OK · se conservan las huellas de las dieciséis salidas y las cuatro tablas originales"
    )


def verify_cloud():
    verify()
    info = json.loads((HERE / "nube/Nube.json").read_text())
    inputs = json.loads((HERE / "nube/matrices.json").read_text())
    closed = json.loads((HERE / "nube/Restauracion.json").read_text())
    assert closed["roleDelta"] == closed["serviceDelta"] == closed["pilotBuckets"] == 0
    assert info["verified"] and info["networks"] == 16
    for k in ["entrena", "verifica"]:
        assert inputs["seeds"][k] == SETS[k]
    assert info["sources"]["input"] == inputs["input"]
    assert info["sources"]["model"] == digest(HERE / "train556.py")
    assert info["sources"]["program"] == digest(HERE / "nube/entrenar556.py")
    presentations = 0
    for i in range(16):
        path = HERE / f"nube/pesos/color{i}.npz"
        row = json.loads(path.with_suffix(".json").read_text())
        assert row["index"] == i and digest(path) == row["sha256"]
        assert all(row[k] == value for k, value in info["sources"].items())
        presentations += row["batch"] * row["steps"]
    assert presentations == info["presentations"]


def example(build=False):
    from verificacion550 import validate

    validate()
    groups = read()
    path = HERE / "Control556.npz"
    s = SETS["control"][0]
    if build:
        x, r, d, m = source(s)
        fields = ["onset", "quality", "center", "rad", "confidence", "second", "veto"]
        meta = [{k: a[k] for k in fields if k in a} for a in m]
        np.savez_compressed(path, x=x, raw=r, d=d, meta=json.dumps(meta))
    with np.load(path, allow_pickle=False) as f:
        z, ab = trace(f["x"], f["raw"], f["d"])
        m = json.loads(str(f["meta"]))
        pre, post = times(s)
        ends = np.asarray([pre + post - r["onset"] for r in m])
        x, r = clip_base(f["x"], f["raw"], ends)
    base = prior(x, r, ab, m)
    d = dict(hands=np.repeat(s, 9), m=m, ends=ends, z=z, ab=ab, base=base)
    ref = groups["control"]["corto"]
    np.testing.assert_allclose(
        base[:, [0, 12]], ref["base"][:9], atol=5e-5, equal_nan=True
    )
    import torch

    from inferir556 import forward, weights
    from train556 import features

    torch.set_num_threads(1)
    with torch.inference_mode():
        sample = features(torch.tensor(z))
        for i in range(16):
            torch.testing.assert_close(
                forward(weights(i), sample), weights(i)(sample), atol=2e-5, rtol=1e-5
            )
    for mode in MODES:
        ref = groups["control"][mode]
        e = run(d, mode)
        a = decide(e, base, mode)
        for k in ["pred", "score", "raw", "radius"]:
            np.testing.assert_allclose(a[k], ref[k][:9], atol=6e-5, equal_nan=True)
        for k in ["end", "net", "event", "posterior", "forecastZones"]:
            np.testing.assert_allclose(e[k], ref[k][:9], atol=6e-5, equal_nan=True)
        assert np.array_equal(a["reason"], ref["reason"][:9])
        # Una cola arbitraria fuera del tiempo de corte no llega a la red.
        c = clip(d, mode)
        z2 = np.where(c[:, :, -1:] > 0, z, 0.0)
        np.testing.assert_array_equal(c, clip(dict(d, z=z2), mode))
    for g in groups.values():
        for mode in MODES:
            a = g[mode]
            assert np.all(a["end"] <= 8.0)
            assert len(set(a["id"])) == len(a["id"])
            assert np.all(a["pred"][np.isfinite(a["pred"])] <= 8.0)
            if mode != "corto":
                assert not any(a["reason"] == "544")
            new = np.isfinite(a["pred"]) & (a["reason"] != "544")
            assert np.all(a["pred"][new] < a["end"][new] - 0.089)
    print(
        "OK · nueve archivos, cuatro cortes, cuatro arquitecturas y conservación de la base"
    )


if __name__ == "__main__":
    verify_history()
    verify_cloud()
    example("--exportar" in sys.argv)
