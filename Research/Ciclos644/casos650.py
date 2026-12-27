"""Reconstrucción de tres pares de demostración tras cerrar 649 y 650."""

import csv
import json
from pathlib import Path

import numpy as np
import torch
from datos602 import family

from banco644 import WORK
from ensayo649 import read_individual
from inferir645 import fingerprint, model

HERE = Path(__file__).resolve().parent
SCENES = (
    (650, 11100443, "Una cifra falsa de 648A"),
    (649, 10900488, "Una lectura que recuperó 648D"),
    (650, 11100273, "Una lectura exclusiva de 648S frente a 648D"),
)


@torch.no_grad()
def curves(group, archive):
    out = []
    obs = family(archive[0]["origen"], group)
    for j, row in zip((0, 6), archive, strict=True):
        kind, t, path, z, q, pos = obs[j]
        if kind != row["caso"] or t != float(row["T90"] or 0):
            raise ValueError("Etiqueta de la escena incorrecta")
        args = [np.asarray(a, dtype="f") for a in (z, q, pos)]
        # Una sola toma por llamada. Se reconstruye la pareja únicamente
        # para presentar las diferencias después de obtener las lecturas.
        decisions = read_individual(*args)
        x = fingerprint(*(torch.from_numpy(a[None]) for a in args))
        nets = [model(i, "cpu")(x) for i in (1, 2, 3)]
        phase = torch.stack([w[3] for w in nets]).mean(0)[0].numpy()
        real = z[20:, :13, 0].mean(1)
        values = {}
        for m in ("641S", "648A", "648D", "648S"):
            r = decisions[m]
            expected = float(row[m] or "nan")
            np.testing.assert_allclose(r, expected, atol=0.001, rtol=0, equal_nan=True)
            values[m] = round(r, 5) if np.isfinite(r) else None
        out.append(
            dict(
                t=round(t, 6) if t else None,
                true=np.round(path.astype(float) * 100, 5).tolist(),
                inferred=np.round(phase.astype(float) * 100, 5).tolist(),
                seen=np.round(real.astype(float), 6).tolist(),
                readings=values,
            )
        )
    return out


def run():
    torch.set_num_threads(1)
    scenarios = []
    for stage, group, title in SCENES:
        with (WORK / f"Predicciones{stage}.csv").open() as stream:
            rows = [
                r
                for r in csv.DictReader(stream)
                if r["grupo"] == str(group)
                and r["condicion"] == "base"
                and r["caso"] in ("llega", "mixta")
            ]
        results = curves(group, rows)
        if max(results[1]["true"]) >= 90 or max(results[0]["true"]) < 90:
            raise ValueError("Este par no corresponde al control previsto")
        scenarios.append(dict(group=group, title=title, stage=stage, curves=results))
        print(group, max(results[1]["true"]), results[1]["readings"])
    data = json.dumps(
        scenarios, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    (WORK / "Casos650.json").write_text(data + "\n")
    template = HERE / "casos650.html.in"
    if template.exists():
        (WORK / "Casos650.html").write_text(
            template.read_text().replace("__SCENES__", data)
        )


if __name__ == "__main__":
    run()
