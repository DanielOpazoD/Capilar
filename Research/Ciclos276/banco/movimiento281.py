"""Repetir sin cambios el cotejo factorial de la ronda anterior sobre 144 manos nuevas."""

from pathlib import Path

from movimiento263 import read_group, report, write

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/ciclos276"


if __name__ == "__main__":
    assert __debug__
    a = read_group(HOME, HERE / "Gemelos281.csv", 96)
    b = read_group(HOME / "confirmacion", HERE / "GemelosConfirmacion.csv", 48)
    assert len({r["seed"] for r in a + b}) == 144
    overlap = len({r["schedule"] for r in a} & {r["schedule"] for r in b})
    write(
        HERE / "Movimiento.json",
        {"sharedSchedules": overlap, "primary": report(a), "confirmation": report(b)},
    )
