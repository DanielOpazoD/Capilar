"""Resultados geométricos portátiles. Las ausencias cuentan en el denominador."""

from pathlib import Path
import json, sys
import numpy as np

root = Path(__file__).resolve().parent


def score(d):
    assert d.shape == (24, 4, 121, 31) and np.isfinite(d[..., :2]).all()
    assert np.all(d[..., 0] == np.arange(121)[None, None, :])
    hidden = np.zeros((4, 121), bool)
    hidden[1:3, 48:57] = True
    hidden[3, 48:] = True
    assert np.all(d[..., 1] == hidden[None])
    visible = d[..., 1] == 0
    out = dict(visible=int(visible.sum()), hidden=int((~visible).sum()), reappear=48)
    results = {"267": d[..., 2]}
    peripherals = {}
    for k, j in [("plano", 3), ("curvo", 17)]:
        accept = d[..., j] == 1
        err = d[..., j + 7 : j + 14]
        assert np.isfinite(err[accept]).all()
        results[k] = np.where(accept, err[..., 0], np.nan)
        peripherals[k] = err[..., 1:]
    # Usar las aceptaciones, jamás el tamaño del error, para cambiar de ruta.
    results["combinado"] = np.where(
        np.isfinite(results["267"]), results["267"], results["curvo"]
    )
    joint = np.isfinite(results["plano"]) & np.isfinite(results["curvo"]) & visible
    out["joint"] = int(joint.sum())
    for k, e in results.items():
        ok = visible & (e <= 0.05)
        false = np.isfinite(e) & ~visible
        wrong = (e > 0.05) & visible
        miss = np.isnan(e) & visible
        assert np.all(ok | wrong | miss | ~visible)
        visibleAgain = ok[:, 1:3, 57:]
        delay = np.argmax(
            np.concatenate([visibleAgain, np.ones((24, 2, 1), bool)], 2), 2
        )
        v = delay[delay < 64]
        out[k] = dict(
            ok=int(ok.sum()),
            miss=int(miss.sum()),
            off=int(wrong.sum()),
            false=int(false.sum()),
            falseHands=int(false.any((1, 2)).sum()),
            substitution=[int(n) for n in false.sum((0, 2))],
            recovered=len(v),
            immediate=int((v == 0).sum()),
            byQuarter=int((v <= 3).sum()),
            delayMedian=float(np.median(v) / 12) if len(v) else None,
            delay90=float(np.quantile(v, 0.9) / 12) if len(v) else None,
            centerMean=float(e[joint].mean()) if k in peripherals else None,
        )
        if k in peripherals:
            peripheral = peripherals[k][joint]
            out[k].update(
                peripheralMean=float(peripheral.mean()),
                peripheral95=float(np.quantile(peripheral, 0.95)),
            )
    return out


def main():
    if len(sys.argv) > 1:
        directory = Path(sys.argv[1])
        np.savez_compressed(
            root / "Registros.npz",
            **{k: np.load(directory / (k + ".npy")) for k in ["surface", "strain"]},
        )
        new = json.loads((directory / "transfer.json").read_text())
        old = json.loads(
            (root.parents[1] / "Ciclos264/continuidad/Transferencia.json").read_text()
        )
        assert new["frames"] == old["frames"] == 1080 and new["n"] == old["n"] == 18
        (root / "Clips.json").write_text(
            json.dumps(dict(new, prior=old["recent"]), indent=1) + "\n"
        )
    with np.load(root / "Registros.npz") as d:
        out = {k: score(d[k]) for k in ("surface", "strain")}
    out["real"] = json.loads((root / "Clips.json").read_text())
    for k in ["prior", "plane", "surface"]:
        u = out["real"][k]
        assert u["within"] <= u["both"] <= u["n"] == sum(u["perVideo"]) <= 1080
    dest = root / "Resultados.json"
    if not dest.exists():
        dest.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    assert out == json.loads(dest.read_text())
    for key in ("surface", "strain"):
        print(
            key,
            [
                (k, v["ok"], v["off"], v["false"], v["recovered"])
                for k, v in out[key].items()
                if isinstance(v, dict)
            ],
        )


if __name__ == "__main__":
    main()
