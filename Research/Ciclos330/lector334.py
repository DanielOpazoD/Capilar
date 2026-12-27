"""Lector individual de laboratorio. El informe externo conserva el tope de 8 segundos."""

from pathlib import Path

from lector328 import complete as baseline

from archivo333 import attach
from entrada334 import prepare
from regla334 import decide, parameters
from senal331 import OBS


def show(t):
    if t >= 8:
        return "≥8 s"
    if t >= 7.995:
        return "<8 s"
    return f"{t:.2f} s".replace(".", ",")


def missing():
    return {
        "244": None,
        "316": None,
        "328": None,
        "334": None,
        "side": None,
        "route": "sin registro",
        "obs": {},
    }


def summarize(z, prior):
    d = decide(z, parameters())
    assert len(prior) == len(d["keep"])
    items = []
    for i, r in enumerate(prior):
        ev = None
        side = None
        if d["keep"][i]:
            tick = r["244"]
            onset = tick["onset"] if tick else float(z["start"][i])
            t, lo, hi = (float(d[k][i]) for k in ("t", "lo", "hi"))
            if not 0 <= lo <= t <= hi <= 9.9:
                raise ValueError("Intervalo inválido")
            ev = {
                "t90": t,
                "lo": lo,
                "hi": hi,
                "onset": onset,
                "at": tick["at"] if tick else onset + 9.9,
            }
            side = int(d["side"][i])
            if not (
                side == 0
                and lo <= 8 <= hi
                or side == -1
                and t < 8
                or side == 1
                and t >= 8
            ):
                raise ValueError("Lado incompatible")
        obs = {k: float(z[k][i]) for k in OBS}
        obs.update({k: float(d[k][i]) for k in ("event", "p8", "timing")})
        items.append(
            {
                **{k: r[k] for k in ("244", "316", "328")},
                "334": ev,
                "side": side,
                "route": str(d["route"][i]),
                "obs": obs,
            }
        )
    return items


def complete(a, prior):
    previous = baseline(a, prior)
    z = attach(a, prior)
    return summarize(z, previous)


def analyze(path):
    data = prepare(Path(path))
    return missing() if data is None else complete(data[0], [data[1]])[0]


def display(result):
    ev = result["334"]
    if not ev:
        return "Sin lectura · " + result["route"]
    if result["side"] == 0:
        return (
            "Cruce estimado · puede estar a ambos lados de 8 s · intervalo desde "
            + show(ev["lo"])
            + " hasta ≥8 s"
        )
    if result["side"] > 0:
        return "T90 estimado ≥8 s · intervalo desde " + show(ev["lo"])
    return (
        "T90 estimado "
        + show(ev["t90"])
        + " · intervalo "
        + show(ev["lo"])
        + " a "
        + show(ev["hi"])
    )


if __name__ == "__main__":
    import argparse

    from sello334 import verify

    parser = argparse.ArgumentParser(description="Capilar 334 · solo investigación")
    parser.add_argument("video", type=Path)
    f = parser.parse_args().video
    verify()
    if not f.is_file():
        parser.error("Video ausente")
    try:
        print(display(analyze(f)))
    except ValueError as exc:
        parser.exit(2, f"Sin lectura · {exc}\n")
