"""Las admisiones nuevas también deben respetar los controles de las rondas previas."""

import json

import numpy as np
from evaluar612 import verify

import decision651
from banco644 import CAMERAS, CONFIRM, EXAM, WORK, cached, rows
from evaluar649 import BASE, rank
from fusion647 import load_observations


def run():
    result = {}
    for b in (*EXAM, *CONFIRM):
        for c in CAMERAS:
            bank = b + c
            obs = rows(bank)
            pred = decision651.candidates(*cached(bank), *load_observations(bank))
            control = np.array([r["caso"] != "llega" for r in obs])
            free = ~np.isfinite(pred[BASE])
            table = {}
            for name, reading in pred.items():
                verify(obs, reading)
                new = free & np.isfinite(reading)
                table[name] = {
                    "alarmasOPendientesNuevas": int((new & control).sum()),
                    "medicionesNuevas": int((new & ~control).sum()),
                }
            result[bank] = table
            print(
                bank,
                [v["alarmasOPendientesNuevas"] for v in table.values()],
                flush=True,
            )
    (WORK / "ControlPrevio651.json").write_text(json.dumps(result, indent=2) + "\n")


def veto(report):
    d = report["decision"]
    records = json.loads((WORK / "ControlPrevio651.json").read_text())
    if set(records) != {p + c for p in (*EXAM, *CONFIRM) for c in CAMERAS}:
        raise ValueError("Faltan series históricas")
    for bank, counters in records.items():
        for name in d["balance"]:
            if counters[name]["alarmasOPendientesNuevas"]:
                d["vetos"][name].append(
                    {
                        "replica": bank[:4],
                        "condicion": bank[4:],
                        "motivos": ["vetoPrevio"],
                    }
                )
                d["elegibles"][name] = False
    d["lector"] = next(iter(rank(d)), BASE)


if __name__ == "__main__":
    run()
