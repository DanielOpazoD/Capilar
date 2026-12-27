"""Perfil descriptivo de candidatos en calibración. Nunca consulta 649 ni 650."""

import csv

import numpy as np
from decision648 import candidates
from evaluar612 import verify

from banco644 import CAMERAS, WORK, cached, rows
from fusion647 import load_observations


def summarize(obs, preds):
    truth = np.array([r["verdad"] or 0 for r in obs])
    y = truth > 0
    origin = np.array([r["origen"] for r in obs])
    pending = np.array([r["caso"] == "pendiente" for r in obs])
    control = ~(y | pending)
    baseline = preds["641S"]
    old = np.isfinite(baseline)
    for key, t in preds.items():
        verify(obs, t)
        valid = np.isfinite(t)
        for name, mask in [
            ("total", np.ones_like(y)),
            ("general", origin == "general"),
        ]:
            both = y & mask & old & valid
            new = valid & mask & ~old
            yield {
                "grupo": name,
                "lector": key,
                "llegadas": np.sum(y & mask),
                "cifras": np.sum(mask & y & valid),
                "aciertos": np.sum(y & mask & (abs(truth - t) < 0.5)),
                "nuevas": np.sum(y & new),
                "retiradas": np.sum(y & mask & old & ~valid),
                "alarmas": np.sum(mask & control & valid),
                "nuevasAlarmas": np.sum(control & new),
                "anticipaciones": np.sum(mask & pending & valid),
                "nuevasAnticipaciones": np.sum(pending & new),
                "mae_comun_641S_s": np.mean(abs(baseline[both] - truth[both])),
                "mae_comun_s": np.mean(abs(t[both] - truth[both])),
            }


def run():
    lines = []
    for split in ("g643", "h643"):
        for camera in CAMERAS:
            bank = split + camera
            values = candidates(*cached(bank), *load_observations(bank))
            lines.extend(
                {"serie": bank, **row} for row in summarize(rows(bank), values)
            )
    with (WORK / "Desarrollo648.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(lines[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)


if __name__ == "__main__":
    run()
