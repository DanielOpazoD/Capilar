"""Usar núcleos liberados por el render para adelantar las últimas extracciones."""

from concurrent.futures import ProcessPoolExecutor
import os, json, time
from capturar82 import HOME, process


def extract(task):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import capturar82 as reader

    path, digest = task
    out = HOME / "raw" / (path.stem + ".npz")
    if out.is_file():
        return
    with TemporaryDirectory(dir=HOME) as d:
        reader.HOME = Path(d)
        (reader.HOME / "raw").mkdir()
        process(task)
        try:
            os.link(reader.HOME / "raw" / out.name, out)
        except FileExistsError:
            pass
        finally:
            reader.HOME = HOME


if __name__ == "__main__":
    while not (HOME / "testigo.json").is_file():
        time.sleep(5)
    with ProcessPoolExecutor(5) as pool:
        for arm in ("testigo", "desafio"):
            n = 60 if arm == "testigo" else 24
            first = 3691001 if arm == "testigo" else 3700001
            tasks = []
            for seed in range(first + n - 1, first - 1, -1):
                name = HOME / arm / f"{seed}.json"
                while not name.exists():
                    time.sleep(3)
                for r in json.loads(name.read_text())[::-1]:
                    tasks.append(
                        pool.submit(
                            extract,
                            (HOME / arm / "clips" / (r["key"] + ".mp4"), r["sha"]),
                        )
                    )
            for i, f in enumerate(tasks, 1):
                f.result()
                if i % 30 == 0 or i == len(tasks):
                    print(arm, i, flush=True)
