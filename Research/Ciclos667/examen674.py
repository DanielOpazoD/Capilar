"""Aplicación ciega del corrector preseleccionado y remuestreo por familia."""

import json
from pathlib import Path

import numpy as np
import torch

from arbol674 import correct
from banco671 import WORK
from evaluar671 import infer, scores, table, weights
from reloj673 import interval
from reserva674 import jobs

HERE = Path(__file__).resolve().parent


def setup():
    spec = json.loads((HERE / "Reloj674.json").read_bytes())
    with np.load(HERE / "Bosque674.npz", allow_pickle=False) as d:
        params = {k: d[k] for k in d.files}
    return weights(HERE / "nube/pesos"), spec, params


def predict(runtime, z, q, pos, old):
    nets, card, params = runtime
    ix = np.flatnonzero(np.isfinite(old))
    new = old.copy()
    if len(ix):
        _, p = infer(nets, z[ix], q[ix], pos[ix])
        new[ix] = correct(old[ix], p, card, params)
    if not np.array_equal(np.isfinite(old), np.isfinite(new)):
        raise ValueError("Cambió una decisión de admisión")
    if np.any((new[ix] <= 0) | (new[ix] > 8) | (abs(new[ix] - old[ix]) > 0.250001)):
        raise ValueError("Corrección fuera de rango")
    return new


def examine():
    model = setup()
    chunks = []
    for extra in (False, True):
        for _, _, path in jobs(extra):
            with np.load(path, allow_pickle=False) as data:
                t, g, c, f, old = [data[k] for k in ("t", "g", "c", "f", "old")]
                if extra and (t <= 8).any():
                    raise ValueError("Se repitieron llegadas")
                new = predict(model, data["z"], data["q"], data["pos"], old)
                chunks.append((f, g, c, t, old, new))
    f, g, c, t, old, new = (
        np.concatenate(values) for values in zip(*chunks, strict=True)
    )
    # Una llegada en cada exposición. La multiplicidad depende del diseño.
    exposure = np.where(c == "nueva", np.where(g == "borde", 1, 2), 3)
    _, first, counts = np.unique(f, return_index=True, return_counts=True)
    if len(first) != 3072 or not np.array_equal(
        counts, exposure[first] * np.where(c[first] == "nueva", 4, 8)
    ):
        raise ValueError("Faltan escenas o se repitieron familias")
    for mask in [t <= 8, (t > 8) & np.isfinite(t)]:
        ids, n = np.unique(f[mask], return_counts=True)
        if not np.array_equal(ids, f[first]) or not np.array_equal(n, exposure[first]):
            raise ValueError("Tamaño o composición de banco incorrectos")
    np.savez(WORK / "examen674.npz", f=f, g=g, c=c, t=t, old=old, new=new)
    return f, g, c, t, old, new


def summarize(data, output="Balance674.csv"):
    f, g, c, t, old, new = data
    masks = {"total": t > 0, "mezcla630": c != "nueva", "luzNueva": c == "nueva"}
    masks.update({s: g == s for s in np.unique(g)})
    masks.update({s: c == s for s in ("base", "tono", "deriva")})
    masks.update(
        {
            "antes6": t < 6,
            "lentas": (t >= 6) & (t <= 8),
            "desde75": (t >= 7.5) & (t <= 8),
        }
    )
    rows = []
    for label, sel in masks.items():
        delta, low, high = interval(t[sel], f[sel], old[sel], new[sel])
        for name, val in [("663C", old), ("674", new)]:
            fields = scores(t[sel], old[sel], val[sel], f[sel])
            rows.append(
                dict(
                    grupo=label,
                    modelo=name,
                    **fields,
                    cambioMAE=delta if name == "674" else None,
                    p025=low if name == "674" else None,
                    p975=high if name == "674" else None,
                )
            )
    table(WORK / output, rows)
    a, b = rows[:2]
    decision = bool(
        b["cambioMAE"] <= -0.005
        and b["p975"] < 0
        and b["aciertos"] >= a["aciertos"]
        and b["aciertosLentos"] >= a["aciertosLentos"]
        and b["fpNuevos"] == b["anticipadasNuevas"] == 0
    )
    return {
        "pasaExamen": decision,
        "sinCambiosDeAdmision": bool(
            np.array_equal(np.isfinite(old), np.isfinite(new))
        ),
        "tomas": len(t),
        "familias": len(np.unique(f)),
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    decision = summarize(examine())
    print(decision)
    (WORK / "Decision674.json").write_text(json.dumps(decision, indent=2) + "\n")
