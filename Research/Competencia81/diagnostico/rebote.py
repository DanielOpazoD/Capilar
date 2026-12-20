"""Sensibilidad posterior al examen, sin selección ni recálculo de la política."""
import csv
import json
import shutil
from pathlib import Path
from unittest.mock import patch

from banco_video80 import alternate, same_prefix
from lector81 import Lector81
from simulador import banco81 as gen

HERE = Path(__file__).resolve().parent
ROOT = gen.ROOT / "rebote"
sim = gen.banco.sim


def series(arm, seed):
    for j, (r, h, stage, amp) in enumerate(gen.series(arm, seed)):
        if r["mode"] == "rebote" and j == 2:
            r = alternate(r, seed, j)
        yield r, h, stage, amp


def run():
    reader = Lector81()
    sim.pool_init()
    out = []
    with (HERE.parent / "Comparacion.csv").open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if (row["group"] not in ("prueba", "testigo") or row["81_valid"] != "True"
                or row["mode"] != "rebote" or float(row["T"]) < 6):
            continue
        seed, arm = int(row["seed"]), row["group"]
        folder = ROOT / arm
        (folder / "clips").mkdir(parents=True, exist_ok=True)
        with patch.multiple(sim, ROOT=ROOT, paint=gen.render, series=series):
            sim.work((arm, seed))
        alt = json.loads((folder / f"{seed}.json").read_text())[2]
        assert alt["mode"] == "completa" and alt["T"] == float(row["T"])
        old = gen.ROOT / arm / "clips" / (row["key"] + ".mp4")
        new = folder / "clips" / (alt["key"] + ".mp4")
        n = round(alt["start"] * 30) + int(alt["T"] * 30) + 1
        same_prefix(old, new, n)
        assert old.read_bytes() != new.read_bytes()
        if (HERE.parent / "Par2A.mp4").read_bytes() == old.read_bytes():
            shutil.copyfile(new, HERE.parent / "SinRebote.mp4")
        result = reader.analizar(new)
        out.append(dict(key=row["key"], group=arm, T=alt["T"], frames=n,
                        original=float(row["81_seconds"]), without=(result["event"] or {}).get("t90"),
                        reason=result["reason"]))
        print(out[-1], flush=True)
    assert len(out) == 5
    (HERE / "Rebote.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    run()
