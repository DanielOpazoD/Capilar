"""Control ilustrativo de 627 ajeno a las métricas de la prueba óptica."""

import json
from pathlib import Path

from adversario618 import adapt

from lector627 import predict
from optica627 import CAMERAS, _family, contrast
from referencia625 import WORK


def reconstruct():
    seed, i = 8205018, 6
    data, labels = _family(seed)
    path = labels[0]["curva"][i]
    # El banco temporal de 627 aplica el ajuste después de la conversión a float32.
    data[1]["z"] = adapt(data[0]["z"], seed).astype("f")
    scene = {
        "id": str(labels[0]["id"][i]),
        "nombre": "La luz imita el final",
        "caso": "mixta",
        "T90": None,
        "curva": path.tolist(),
        "seleccion": "Control retrospectivo de 627, fuera del resumen óptico.",
    }
    for j, name in enumerate(CAMERAS):
        obs = data[j]
        args = [obs[k][i] for k in ("z", "q", "pos")]
        t, _, parts, _, _ = predict(*args, "627")
        if t is None or path.max() >= 0.90 or predict(*args, "629")[0] is not None:
            raise ValueError("No se reproduce el fallo de 627 o el veto de 629")
        signal = contrast(obs["z"])[i]
        y = labels[j]["y"][i].copy()
        y[:, 2] = signal - contrast(data[0]["z"])[i]
        scene[name] = {
            "observado": signal.tolist(),
            "objetivo": y.tolist(),
            "modelo": parts.tolist(),
            "tiempo627": t,
        }
    return scene


if __name__ == "__main__":
    (Path(WORK) / "Ejemplo628.json").write_text(
        json.dumps(reconstruct(), ensure_ascii=False, allow_nan=False) + "\n"
    )
