"""Calcular el reto de 191 en paralelo a la generación de las películas."""

import time
from concurrent.futures import ProcessPoolExecutor
from extraer188 import folders, process, one


def main():
    root = folders(191)[-1]
    seen = set()
    deadline = time.monotonic() + 1800
    with ProcessPoolExecutor(3) as pool:
        while len(seen) < 768:
            if time.monotonic() > deadline:
                raise TimeoutError("Faltan MP4")
            tasks = [
                (root, root / "reto" / "clips" / (p.stem + ".mp4"))
                for p in sorted((root / "raw").glob("*.npz"))
                if p.stem not in seen and "." not in p.stem
            ]
            if not tasks:
                time.sleep(3)
                continue
            for (folder, path), out in zip(
                tasks, pool.map(one, tasks, chunksize=3), strict=True
            ):
                seen.add(path.stem)
                if len(seen) % 48 == 0:
                    print(len(seen), time.ctime(), flush=True)
        while not (root / "registros.json").is_file():
            if time.monotonic() > deadline:
                raise TimeoutError("Falta registro")
            time.sleep(2)
        process(191, pool)


if __name__ == "__main__":
    main()
