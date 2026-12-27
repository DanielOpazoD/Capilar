"""Separar el ajuste, las predicciones ciegas y la apertura de cada archivo de referencia."""

import hashlib
import json
import sys

import numpy as np

from lotes564 import HERE, TEST, WORK

SEAL = HERE / "Sello568.json"
BLIND = HERE / "Ciego568.json"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, x):
    with p.open("x") as f:
        f.write(json.dumps(x, indent=2, allow_nan=False) + "\n")


def manifest():
    from sellar562 import verify as previous

    previous()
    old = HERE.parent / "Ciclos558"
    s = json.loads((old / "SelloR562.json").read_text())
    assert all(sha(old / k) == v for k, v in s.items())
    files = [
        "Plan.md",
        "Decision567.md",
        "lotes564.py",
        "banco564.py",
        "procesar564.py",
        "huella565.py",
        "banco565.py",
        "train566.py",
        "lectura566.py",
        "arbitro567.py",
        "lector568.py",
        "examen568.py",
        "evaluar568.py",
        "serie564.py",
        "prefijos567.py",
        "placebo567.py",
        "Ajuste567.json",
        "Tiempo567.npz",
        "Acierto567.npz",
        "Llegada567.npz",
        "nube/entrenar566.py",
        "nube/matrices.json",
        "nube/Nube.json",
        "nube/Restauracion.json",
    ]
    files += sorted(
        str(p.relative_to(HERE)) for p in (HERE / "nube/pesos").glob("color*")
    )
    assert len([f for f in files if "pesos/" in f]) == 32
    return {p: sha(HERE / p) for p in files + ["../Ciclos558/SelloR562.json"]}


def verify():
    if manifest() != json.loads(SEAL.read_text()):
        raise RuntimeError("Se modificó el lector congelado")


def predictions():
    import procesar564  # noqa: F401

    # Importar el catálogo de las nuevas manos antes que el resto del lector.
    from decision561 import decide
    from lecturas561 import measure, panel
    from memoria562 import test
    from paneles558 import seeds
    from secuencia560 import clip, limits

    from arbitro567 import decide as chosen
    from banco565 import USED
    from huella565 import build
    from lector568 import read
    from lectura566 import predict

    verify()
    hashes = {}
    assert not BLIND.exists()
    for key in TEST:
        d, z = panel(key)
        ends = limits(d, 8)
        previous = [measure(d, z, limits(d, c)) for c in [6, 7, 8]]
        a = previous[-1]
        a.update(decide(a))
        a.update(test(previous))
        x = np.concatenate([build(s)[0] for s in seeds(key)])
        np.testing.assert_allclose(x[:, :, :120], z, rtol=1e-6, atol=1e-6)
        e = {k: a[k] for k in (*USED, "pred", "predR", "memory", "original")}
        e.update(predict(clip(x, ends)))
        e.update(chosen(e))
        # Una sola toma desde las matrices de cámara, sin sus gemelos.
        ix = [0, 4, 8]
        sample = dict(
            x=x[ix],
            old=d["old"][ix],
            ab=d["ab"][ix],
            meta=json.dumps([d["m"][i] for i in ix]),
            end=ends[ix],
        )
        for k in ("pred568", "time568", "confidence"):
            sample[k] = e[k][ix]
        for j in ix:
            one = read(
                x[j : j + 1],
                d["old"][j : j + 1],
                d["ab"][j : j + 1],
                [d["m"][j]],
                ends[j : j + 1],
            )
            for k, v in one.items():
                np.testing.assert_allclose(
                    v, e[k][j : j + 1], equal_nan=True, atol=1e-4, rtol=1e-5
                )
        dest = WORK / f"ciego-{key}.npz"
        np.savez_compressed(dest, **e, hands=d["hands"], dt=d["dt"])
        hashes[key] = sha(dest)
        np.savez_compressed(HERE / f"Ejemplo568-{key}.npz", **sample)
        print(key, len(x), hashes[key], flush=True)
    write(
        BLIND,
        dict(
            sello=sha(SEAL),
            series=hashes,
            ejemplos={key: sha(HERE / f"Ejemplo568-{key}.npz") for key in TEST},
        ),
    )


def reveal():
    import procesar564  # noqa: F401

    from referencia562 import truth
    from secuencia560 import setdata


    verify()
    checks = json.loads(BLIND.read_text())
    assert checks["sello"] == sha(SEAL) and set(checks["series"]) == set(TEST)
    for key in TEST:
        assert sha(WORK / f"ciego-{key}.npz") == checks["series"][key]
    items = []
    for key in TEST:
        with np.load(WORK / f"ciego-{key}.npz", allow_pickle=False) as f:
            p = dict(f)
        labels = truth(setdata(key), 8, sealed=True)
        np.testing.assert_array_equal(labels["seed"], p["hands"])
        assert not set(labels) & set(p)
        items.append(dict(**p, **labels, panel=np.repeat(key, len(p["hands"]))))
    results = HERE / "Examen568.npz"
    assert not results.exists()
    np.savez_compressed(
        results, **{k: np.concatenate([q[k] for q in items]) for k in items[0]}
    )
    print("Examen", sha(results))


def replay():
    from lector568 import read

    verify()
    checks = json.loads(BLIND.read_text())
    assert checks["sello"] == sha(SEAL)
    for key in TEST:
        path = HERE / f"Ejemplo568-{key}.npz"
        assert sha(path) == checks["ejemplos"][key]
        with np.load(path, allow_pickle=False) as indata:
            d = dict(indata)
        for i in range(len(d["x"])):
            pred = read(
                d["x"][i : i + 1],
                d["old"][i : i + 1],
                d["ab"][i : i + 1],
                [json.loads(str(d["meta"]))[i]],
                d["end"][i : i + 1],
            )
            for k in ("pred568", "time568", "confidence"):
                np.testing.assert_allclose(
                    pred[k], d[k][i : i + 1], atol=1e-4, rtol=1e-5, equal_nan=True
                )
    print("Nueve tomas coinciden fuera del lote.")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sellar":
        write(SEAL, manifest())
    elif mode == "ciego":
        predictions()
    elif mode == "abrir":
        reveal()
    elif mode == "repetir":
        replay()
    else:
        raise ValueError(mode)
