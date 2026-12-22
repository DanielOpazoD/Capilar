"""Comparar imágenes de reposo decodificadas a la resolución del rastreador."""

from pathlib import Path

from escenas245 import BUILD, cv, scan
from prefijos import get, write

HERE = Path(__file__).resolve().parent


def main():
    assert __debug__
    cv.setNumThreads(1)
    by_seed, by_image = {}, {}
    previous = get(HERE.parents[1] / "Ciclos240/banco/Escenas.json")
    report = {}
    for key, folder, counts in (
        ("239", "ciclos234/banco", (240, 1920)),
        ("extra239", "ciclos234/extra", (64, 576)),
        ("245", "ciclos240/banco", (240, 1920)),
        ("251", "ciclos246/banco", (240, 1920)),
    ):
        report[key] = scan(BUILD / folder, by_seed, by_image, counts)
        if key != "251":
            assert report[key] == previous[key]
    assert len(by_seed) == len(by_image) == 784
    write(HERE / "Escenas.json", report)
    print("784 primeras imágenes diferentes en 6336 videos")


if __name__ == "__main__":
    main()
