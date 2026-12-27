"""Ablación posterior. Mantiene las admisiones y las fechas de emisión del 244."""

from pathlib import Path
from lector250 import analyze, show


def restrict(r):
    ref = r.get("244")
    if ref is None:
        return {"250": None, "via": "sin confirmación del lector 244"}
    event = r["250"]
    if (
        event is None
        or abs(event["onset"] - ref["onset"]) > 1e-5
        or abs(event["at"] - ref["at"]) > 1e-5
    ):
        raise ValueError("Diferencia de admisión o de origen entre los lectores")
    return {"250": dict(ref, t90=event["t90"]), "via": "reloj sobre admisión 244"}


def read_video(path):
    from anatomia222 import c

    times, _ = c.atlas80.decode(path)
    if not len(times) or times[-1] < 9.9:
        return {"250": None, "via": "Faltan 9,9 s de observación tras la retirada"}
    return restrict(analyze(path))


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(
        description="Capilar experimental · admisión 244 y reloj 250"
    )
    p.add_argument("video", type=Path)
    try:
        print("Investigación ·", show(read_video(p.parse_args().video)))
    except (ValueError, FileNotFoundError) as e:
        p.exit(2, f"Sin cifra · {e}\n")
