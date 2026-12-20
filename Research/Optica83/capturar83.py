"""Descodificación, registro y extracción sin consultar referencias del examen."""

from concurrent.futures import ProcessPoolExecutor
import json, time
from pathlib import Path
import capturar82

HOME = Path(__file__).resolve().parents[2] / "build/r83"
SETS = {
    "prueba": range(3720001, 3720049),
    "testigo": range(3721001, 3721049),
    "desafio": range(3730001, 3730025),
}


def process(task):
    capturar82.HOME = HOME
    capturar82.process(task)


def main():
    (HOME / "raw").mkdir(exist_ok=True)
    with ProcessPoolExecutor(7) as pool:
        jobs = []
        todo = {(g, s) for g, seeds in SETS.items() for s in seeds}
        while todo:
            for g, s in sorted(todo):
                f = HOME / g / f"{s}.json"
                if not f.is_file():
                    continue
                rows = json.loads(f.read_text())
                assert len(rows) == (6 if g == "desafio" else 10)
                for r in rows:
                    jobs.append(
                        pool.submit(
                            process,
                            (HOME / g / "clips" / (r["key"] + ".mp4"), r["sha"]),
                        )
                    )
                todo.remove((g, s))
            for j in jobs:
                if j.done():
                    j.result()
            time.sleep(2)
        for j in jobs:
            j.result()
        print(len(jobs), flush=True)


if __name__ == "__main__":
    main()
