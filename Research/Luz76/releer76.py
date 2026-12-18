"""Comprobar desde los MP4 los rescates de ambas pruebas y muestras de referencia."""

import cv2 as cv
import torch
from capas66 import save, sha

from bancos76 import HERE, HOME, NEW  # isort: skip
from base74 import read
from politica76 import FROZEN

from evaluar76 import evaluate
from lector76 import Lector76


def repeat():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = Lector76()
    token = {"t90": 1.3}
    assert (
        reader.medir(None, None, previo=token) is token
        and reader.medir(None, None, previo=None) is None
        and not reader.enabled
    )
    results = []
    for g in NEW:
        data = evaluate(g)
        for name in ("examen", "replica"):
            folder = HOME / g / name
            table = [r for r in data if r["name"] == name]
            source = {r["key"]: r for r in read(HOME / "series" / f"{g}-{name}.json")}

            def target(a):
                return [r for r in table if r["z"] and a(r)][:2]

            chosen = (
                [r for r in table if r["new"] and not r["before"]]
                + target(lambda r: r["before"])
                + target(lambda r: r["76"]["fp"])
                + target(lambda r: not r["new"] and not r["T"])
                + target(lambda r: not r["new"] and r["T"])
            )
            chosen = list({r["key"]: r for r in chosen}.values())
            for r in chosen:
                key = r["key"]
                meta = next(
                    z for z in read(folder / f"{r['seed']}.json") if z["key"] == key
                )
                path = folder / "clips" / (key + ".mp4")
                assert sha(path) == meta["sha"]
                row = reader.analizar(path, previo=source[key]["first"])
                diffs = {}
                for field, k in (
                    ("previous74", "event"),
                    ("previous75C", "before"),
                    ("event", "new"),
                ):
                    assert bool(row[field]) == bool(r[k]), (g, key, field)
                    if row[field]:
                        diffs[k] = abs(row[field]["t90"] - r[k]["t90"])
                        assert diffs[k] < 1 / 30
                if r["z"]:
                    diffs["mix"] = abs(row["profile76"]["t"] - r["z"]["t"])
                    assert diffs["mix"] < 1 / 30
                    diffs["selector"] = abs(row["route76"]["t"] - r["route"]["t"])
                    assert diffs["selector"] < 1 / 30
                results.append(
                    dict(
                        key=key, group=g, source=name, why=row["reason76"], diffs=diffs
                    )
                )
            print(g, name, len(chosen), flush=True)
    save(
        HERE / "Relectura.json",
        dict(policy=sha(FROZEN), clips=results, serviceUnchanged=True),
    )


if __name__ == "__main__":
    repeat()
