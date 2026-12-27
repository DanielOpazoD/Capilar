"""Aprender solo de manos históricas. La verdad de las series nuevas se consulta en evaluar556."""

import json
import sys
from hashlib import sha256

import numpy as np

from archivo556 import clip, dataset
from campos552 import HERE, TEST, WORK
from decision556 import calibrate, decide, join
from dinamica554 import indicators
from inferir556 import predict

MODES = ("corto", "4", "6", "8")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def manifest():
    names = [
        "Plan.md",
        "campos552.py",
        "nivel552.py",
        "matrices552.py",
        "fisica554.py",
        "dinamica554.py",
        "train556.py",
        "inferir556.py",
        "decision556.py",
        "archivo556.py",
        "cache556.py",
        "estres555.py",
        "lector556.py",
        "verdad556.py",
        "politica556.py",
        "banco555.py",
        "propiedad555.py",
        "Ajuste556.json",
        "Confianza-corto.npz",
        "Confianza-extendido.npz",
        "nube/entrenar556.py",
        "nube/matrices.json",
        "nube/Nube.json",
        "nube/Restauracion.json",
        "evaluar556.py",
        "revelar556.py",
    ]
    files = [HERE / k for k in names] + sorted((HERE / "nube/pesos").glob("color*"))
    assert len(files) == len(names) + 32
    return {str(p.relative_to(HERE)): digest(p) for p in files}


def verify():
    if manifest() != json.loads((HERE / "Sello556.json").read_text()):
        raise ValueError("Cambió la versión que se utilizó para el examen")


def run(d, mode):
    z = clip(d, mode)
    # El lote de predicción recibe únicamente las muestras ya visibles.
    return indicators(z, d["ab"], d["m"], predict(z))


def store(group, mode, d, e):
    a = decide(e, d["base"], mode)
    path = WORK / "salidas" / f"{group}-{mode}.npz"
    path.parent.mkdir(exist_ok=True)
    np.savez_compressed(path, **e, **a, base=d["base"], hands=d["hands"])
    return path


def fit():
    from verdad556 import truth

    assert not (HERE / "Sello556.json").exists()
    config = {}
    for name, modes in [("corto", MODES[:1]), ("extendido", MODES[1:])]:
        d = dataset("ajuste", name != "corto")
        votes = []
        targets = []
        for mode in modes:
            v = run(d, mode)
            print("observaciones de desarrollo", mode, len(v["net"]), flush=True)
            votes.append(v)
            targets.append(truth(d, mode))
        stacked = {k: np.concatenate([d[k]] * len(modes)) for k in ("base", "hands")}
        config[name] = calibrate(stacked, join(votes), join(targets), name)
    (HERE / "Ajuste556.json").write_text(
        json.dumps(config, indent=2, allow_nan=False) + "\n"
    )


def freeze():
    assert not (HERE / "Sello556.json").exists()
    (HERE / "Sello556.json").write_text(json.dumps(manifest(), indent=2) + "\n")
    print("Sello de la decisión", digest(HERE / "Sello556.json"))


def test(group):
    verify()
    assert group in TEST
    d = dataset(group)
    hashes = {}
    for mode in MODES:
        e = run(d, mode)
        # Persistir antes de revelar. El nombre del archivo solo identifica el panel.
        path = store(group, mode, d, e)
        hashes[mode] = digest(path)
        print(group, mode, "guardado", flush=True)
    (WORK / "salidas" / f"{group}.json").write_text(json.dumps(hashes))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "ajuste":
            fit()
        elif arg == "sellar":
            freeze()
        else:
            test(arg)
