"""Análisis de laboratorio. No activa un candidato nuevo en la app ni cambia el T90 de 544."""

import argparse
import json
from pathlib import Path

import numpy as np

from archivo556 import clip_base, prior
from campos552 import HERE, SAMPLES, frames, track
from dinamica554 import indicators
from inferir556 import predict
from nivel552 import T, regional, trace, truncate
from politica556 import digest, verify
from sensibilidad556 import dual


def read_video(path):
    from sensor534 import read

    try:
        return frames(path)
    except ValueError:
        v = read(path)
        if v[-1][-1] > 5.0 or np.max(abs(np.diff(v[-1]) - 1 / 30)) > 0.009:
            raise ValueError("Cadencia fuera del protocolo de 30 fps")
        return v


def number(n):
    return round(float(n), 4) if np.isfinite(n) else None


def research(v):
    x, m, r, d, _ = track(v)
    dt = v[-1][-1] - m["onset"]
    row = dict(
        retirada=number(m["onset"]),
        duracionPosterior=number(dt),
        indiceCentro=number(m["confidence"]),
        indiceAlternativo=number(m["second"]),
    )
    if m["onset"] < 0.55 or m["quality"] < 4:
        return dict(**row, estado="Retirada incierta")
    if m["veto"] or m["confidence"] < 0.9 or m["second"] > 0.05:
        return dict(
            **row,
            estado="No se puede distinguir el tejido objetivo con suficiente confianza",
        )
    if dt < 1.2:
        return dict(**row, estado="Observación insuficiente")
    pick = np.r_[np.arange(66), SAMPLES[28:] - 7]
    x = x[None, pick]
    r = r[None, pick]
    z, ab = trace(x, r, d[None])
    if not np.all(z[0, T <= min(dt, 8.0) + 1e-5, -1]):
        return dict(**row, estado="Faltan fotogramas")

    def describe(z):
        s = indicators(z, ab, [m], predict(z))
        c, w = regional(z)
        use = T >= s["end"][0] - 0.20001
        mass = w[0, use].sum(0)
        now = (c[0, use] * w[0, use]).sum(0) / mass.clip(0.01)
        level = s["forecastZones"][0]
        weight = s["hit"][0]
        zones = [
            dict(
                zona=i + 1,
                reciente=number(now[i]),
                pronostico=number(level[i]),
                combinado=number((1.0 - weight) * level[i] + weight * now[i]),
            )
            if mass[i] > 0.10
            else None
            for i in range(9)
        ]
        return dict(
            tiempoVisto=number(s["end"][0]),
            soporte=bool(s["ok"][0]),
            mesetaEstricta=bool(s["equivalent"][0]),
            indiceDeCruce=number(weight),
            dispersionRelojes=number(s["spread"][0]),
            zonas=zones,
        )

    time = min(2.0, dt)
    use = truncate(z, [time])
    if time < 1.7:
        return dict(
            **row, estado="Fuera de la ventana de evaluación", observacion=describe(use)
        )
    a, b = clip_base(x, r, np.asarray([time]))
    previous = prior(a, b, ab, [m])
    data = dual(use, ab, [m], previous)
    out = dict(
        **row,
        estado="Lectura experimental",
        corte=number(time),
        t90Base544=number(data["old"][0]),
        t90Experimental556=number(data["original"][0]),
        t90Experimental556R=number(data["robust"][0]),
        observacion=describe(use),
    )
    if dt > 2.2:
        out["seguimiento"] = describe(truncate(z, [min(8.0, dt)]))
    return out


def analyze(path):
    from evaluar550 import seal
    from sellar544 import verify as legacy

    verify()
    legacy()
    assert seal() == json.loads((HERE.parent / "Ciclos546/Sello550.json").read_text())
    assert all(
        digest(HERE / key) == h
        for key, h in json.loads((HERE / "SelloR556.json").read_text()).items()
    )
    try:
        row = research(read_video(path))
    except ValueError as e:
        row = {"estado": str(e)}
    return {
        "uso": "Investigación. Sin validación clínica. Contraste en unidades relativas.",
        **row,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    print(
        json.dumps(
            analyze(parser.parse_args().archivo),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    )
