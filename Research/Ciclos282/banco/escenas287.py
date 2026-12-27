"""Comparar imágenes de reposo decodificadas a la resolución del rastreador."""

from pathlib import Path

from escenas245 import BUILD, cv, scan
from prefijos import get, write

HERE = Path(__file__).resolve().parent


def main():
    assert __debug__
    cv.setNumThreads(1)
    by_seed, by_image = {}, {}
    previous = get(HERE.parents[1] / "Ciclos276/banco/Escenas.json")
    report = {}
    for key, folder, counts in (
        ("239", "ciclos234/banco", (240, 1920)),
        ("extra239", "ciclos234/extra", (64, 576)),
        ("245", "ciclos240/banco", (240, 1920)),
        ("251", "ciclos246/banco", (240, 1920)),
        ("extra251", "ciclos246/confirmacion/banco", (48, 384)),
        ("257", "ciclos252/banco", (240, 1920)),
        ("extra257", "ciclos252/confirmacion/banco", (48, 384)),
        ("263", "ciclos258/banco", (240, 1920)),
        ("extra263", "ciclos258/confirmacion/banco", (48, 384)),
        ("269", "ciclos264/banco", (240, 1920)),
        ("extra269", "ciclos264/confirmacion/banco", (48, 384)),
        ("275", "ciclos270/banco", (240, 1920)),
        ("extra275", "ciclos270/confirmacion/banco", (48, 384)),
        ("281", "ciclos276/banco", (240, 1920)),
        ("extra281", "ciclos276/confirmacion/banco", (48, 384)),
        ("287", "ciclos282/banco", (240, 1920)),
        ("extra287", "ciclos282/confirmacion/banco", (48, 384)),
    ):
        report[key] = scan(BUILD / folder, by_seed, by_image, counts)
        if key not in ("287", "extra287"):
            assert report[key] == previous[key]
    assert len(by_seed) == len(by_image) == 2560
    write(HERE / "Escenas.json", report)
    print("2560 primeras imágenes diferentes en 20544 videos")


if __name__ == "__main__":
    main()
