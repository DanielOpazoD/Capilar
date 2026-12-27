"""Control sin etiquetas de desenlace. Igualdad de ventanas heredadas y desvío de las nuevas."""

from pathlib import Path
import hashlib, json, sys
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "build"
CACHE = BUILD / "ciclos186" / "ventanas"


def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()


def check(k):
    home = BUILD / "ciclos186" / "banco" if k == 191 else BUILD / f"ciclos{k - 5}"
    bank = home / "estres"
    with np.load(CACHE / f"{k}.npz") as f:
        x = f["x"]
        ids = f["keys"].tolist()
    raw = json.loads((bank / "registros.json").read_text())
    keys = [r["key"] for r in raw if r["idx"] is not None]
    assert len(raw) == 768 and keys == ids and len(set(keys)) == len(keys)
    assert x.shape == (len(keys), 75, 66) and np.isfinite(x).all()
    baseline = np.load(
        bank / "x.npy" if k == 191 else home / "observaciones" / "estres.npy"
    )[:, :, -66:]
    original = x[:, ::2]
    np.testing.assert_allclose(original, baseline, atol=1e-6, rtol=0)
    midpoint = x[:, 1::2]
    algebra = (original[:, 1:] + original[:, :-1]) * 0.5
    absdiff = abs(midpoint - algebra)
    count = int((absdiff.max(2) > 1e-6).sum())
    assert count > 0
    report = dict(
        campaign=k,
        profiles=len(keys),
        sha256Data=digest(x),
        sha256Keys=hashlib.sha256("".join(keys).encode()).hexdigest(),
        originalMaxError=float(abs(original - baseline).max()),
        extra=len(x) * 37,
        extraDifferentFromMean=count,
        extraMedianAbsoluteDiff=float(np.median(absdiff)),
    )
    if k == 149 and (CACHE / "149interpolado.npz").exists():
        with np.load(CACHE / "149interpolado.npz") as f:
            old = f["x"]
            assert f["keys"].tolist() == ids
        np.testing.assert_array_equal(original, old[:, ::2])
        shift = abs(midpoint - old[:, 1::2])
        report["changeAfterRemovingFuturePrior"] = dict(
            median=float(np.median(shift)),
            p95=float(np.quantile(shift, 0.95)),
            max=float(shift.max()),
        )
    return report


if __name__ == "__main__":
    assert __debug__
    for k in map(int, sys.argv[1:]):
        result = check(k)
        file = Path(__file__).with_name(f"Auditoria{k}.json")
        if file.exists():
            known = json.loads(file.read_text())
            if k == 149 and not (CACHE / "149interpolado.npz").exists():
                known.pop("changeAfterRemovingFuturePrior", None)
                print(
                    "Sin archivo auxiliar, se comprueba solo el anclaje definitivo de 149"
                )
            assert result == known
        else:
            file.write_text(json.dumps(result, indent=2) + "\n")
        print(result)
