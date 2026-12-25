"""Sellar los lectores antes de ejecutar los tres paneles y revelar las referencias al final."""

import json
import sys

import numpy as np

from decision561 import decide
from lecturas561 import measure, panel
from paneles558 import HERE, NEW, WORK
from secuencia560 import CUTS, clip, digest, limits

SEAL = HERE / "Sello562.json"
PRED = HERE / "Ciego562.json"
OBS = WORK / "salidas"


def manifest():
    files = [
        HERE / f
        for f in (
            "Plan.md",
            "Ampliacion561.md",
            "banco558.py",
            "paneles558.py",
            "camara558.py",
            "optica559.py",
            "referencia559.py",
            "Transferencia559.npy",
            "secuencia560.py",
            "densidad561.py",
            "pulso561.py",
            "Avance561.npz",
            "perfiles561.py",
            "reloj561.py",
            "lecturas561.py",
            "decision561.py",
            "Ajuste561.json",
            "Voto561.npz",
            "referencia562.py",
            "control562.py",
            "sellar562.py",
            "lector562.py",
            "evaluar562.py",
            "estres562.py",
            "Confirmacion562.md",
            "Cola562.npz",
            "cola562.py",
            "Retardo562.json",
        )
    ]
    for root in (HERE, HERE / "onda"):
        files.append(root / "train562.py")
        files.extend(
            root / "nube" / file
            for file in [
                "entrenar562.py",
                "matrices.json",
                "Nube.json",
                "Restauracion.json",
            ]
        )
        weights = sorted((root / "nube/pesos").glob("color*"))
        assert len(weights) == 32
        files.extend(weights)
    result = {str(p.relative_to(HERE)): digest(p) for p in files}
    result["556"] = digest(HERE.parent / "Ciclos552/Sello556.json")
    return result


def verify():
    from politica556 import verify as old

    old()
    if json.loads(SEAL.read_text()) != manifest():
        raise ValueError("Lectores modificados")


def freeze():
    assert not SEAL.exists() and not PRED.exists()
    s = manifest()
    SEAL.write_text(json.dumps(s, indent=2) + "\n")
    verify()
    print("Regla sellada", digest(SEAL))


def blind():
    verify()
    assert not PRED.exists()
    OBS.mkdir(exist_ok=True)
    hashes = {}
    for name in NEW:
        d, z = panel(name)
        for cut in CUTS:
            cap = limits(d, cut)
            v = measure(d, z, cap, both=True)
            out = decide(v)
            path = OBS / f"{name}-{cut}.npz"
            col = clip(z, cap)
            np.savez_compressed(
                path,
                **v,
                **out,
                hands=d["hands"],
                duration=cap,
                observed=col[:, :, :60],
            )
            hashes[path.name] = digest(path)
            print(path.name, len(z), hashes[path.name][:12], flush=True)
        # Primera mano reproducible, sin identificador como entrada al modelo.
        if name == next(iter(NEW)):
            path = HERE / "Repeticion562.npz"
            np.savez_compressed(
                path,
                x=z[:9],
                ab=d["ab"][:9],
                old=d["old"][:9],
                m=json.dumps(d["m"][:9]),
                ends=cap[:9],
                pred=out["pred"][:9],
                estimate=out["estimate"][:9],
                scores=out["score"][:9],
            )
    verify()
    # Todos los prefijos se han guardado. La verificación suplementaria se graba aparte.
    from cola562 import test

    late = {}
    for name in NEW:
        with np.load(OBS / f"{name}-8.npz", allow_pickle=False) as f:
            readout = {k: f[k] for k in f.files if f[k].ndim == 1}
        details = test(name, readout)
        path = OBS / f"{name}-extra.npz"
        np.savez_compressed(path, **details)
        late[name] = digest(path)
    PRED.write_text(
        json.dumps(
            dict(
                sello=digest(SEAL),
                salidas=hashes,
                extra=late,
                repeticion=digest(HERE / "Repeticion562.npz"),
            ),
            indent=2,
        )
        + "\n"
    )
    verify_predictions()


def verify_predictions():
    verify()
    p = json.loads(PRED.read_text())
    assert p["sello"] == digest(SEAL)
    assert set(p["salidas"]) == {f"{n}-{k}.npz" for n in NEW for k in CUTS}
    assert set(p["extra"]) == set(NEW)
    for name, h in p["extra"].items():
        assert h == digest(OBS / f"{name}-extra.npz")
    for name, h in p["salidas"].items():
        assert h == digest(OBS / name)


def reveal():
    verify_predictions()
    from referencia562 import truth
    from secuencia560 import setdata

    data = []
    for name in NEW:
        d = setdata(name)
        for cut in CUTS:
            with np.load(OBS / f"{name}-{cut}.npz", allow_pickle=False) as f:
                e = {k: f[k] for k in f.files if f[k].ndim == 1}
            if cut == 8:
                with np.load(OBS / f"{name}-extra.npz", allow_pickle=False) as delayed:
                    e.update(dict(delayed))
            else:
                e.update(
                    {
                        k: np.full(len(e["hands"]), np.nan)
                        for k in ["post", "votePost", "tailPost"]
                    }
                )
            r = truth(d, cut, sealed=True)
            assert not set(e) & set(r) and np.array_equal(r["seed"], e["hands"])
            data.append(dict(group=np.repeat(name, len(d["z"])), **e, **r))
    dest = HERE / "Examen562.npz"
    np.savez_compressed(
        dest, **{k: np.concatenate([d[k] for d in data]) for k in data[0]}
    )
    print("Examen", digest(dest))


if __name__ == "__main__":
    for name in sys.argv[1:]:
        {"sellar": freeze, "ciego": blind, "revelar": reveal}[name]()
