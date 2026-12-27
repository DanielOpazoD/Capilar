"""Auditoría posterior para distinguir preservación de señal y simple aplanamiento."""

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def gain(scores, truth):
    valid = np.isfinite(scores[..., 0])
    # Mediana de pendientes por persona con señal suficiente.
    betas = []
    for s, t, v in zip(scores, truth, valid, strict=True):
        y = s[v]
        x = t[v]
        if len(x) < 10 or np.ptp(x) < 0.05:
            continue
        x = x - x.mean()
        betas.append(x @ y / (x @ x))
    selected = truth[valid]
    early = selected > 0.05
    errors = abs(scores[valid] - selected[:, None])
    return {
        "personas": len(betas),
        "gananciaMediana": np.median(betas, axis=0).round(5).tolist(),
        "errorCero": round(float(np.mean(selected)), 6),
        "errorTempranoCero": round(float(np.mean(selected[early])), 6),
        "tempranos": int(early.sum()),
        "errorTemprano": np.mean(errors[early], axis=0).round(6).tolist(),
    }


def compare():
    out = {}
    with np.load(HERE / "Datos.npz", allow_pickle=False) as f:
        for j, label in enumerate(["luz", "reflejo"]):
            out[label] = gain(
                f["prueba_scores"][:, 0, 2:, :, j, 0, 2:], f["prueba_truth"][:, 2:]
            )
    with np.load(HERE / "Contraste.npz", allow_pickle=False) as f:
        delta = f["delta"]
        assert delta.shape == (18, 6, 2, 4, 4)
        np.testing.assert_array_equal(delta[:, :, 0, 2], delta[:, :, 0, 3])
        for j, light in enumerate(["luz", "reflejo"]):
            for i, scope in enumerate(["local", "amplio", "uniforme", "camara"]):
                effect = delta[:, :, j, i]
                y = effect[np.isfinite(effect).all(axis=-1)]
                out[f"{light}_{scope}"] = {
                    "pares": len(y),
                    "mediana": np.median(y, axis=0).round(6).tolist(),
                    "errorRespectoEntrada": np.mean(
                        abs(y - (0 if scope == "camara" else 0.04)), axis=0
                    )
                    .round(6)
                    .tolist(),
                }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exportar", action="store_true")
    args = parser.parse_args()
    stats = compare()
    result = HERE / "Contraste.json"
    if args.exportar:
        result.write_text(json.dumps(stats, indent=2, allow_nan=False) + "\n")
    assert stats == json.loads(result.read_text())
    print("Contraste posterior verificado.")
