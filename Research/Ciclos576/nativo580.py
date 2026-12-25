"""Lectura de series 570 con una ventana de 8 s y otra auxiliar de 10 s.

No hay importaciones de una red. Se escribe la referencia de cada fila fuera de la matriz.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from anillo568 import measure
from directa573 import colors, emergence, integrate, observe
from serie564 import require

from observacion576 import WORK, features

ERRORS = (AssertionError, IndexError, KeyError, TypeError, ValueError, OverflowError)


def _clip(doc, deadline):
    """Corta por tiempo en orden de captura, sin comprobar los datos posteriores."""
    aux = doc["auxiliary570"]
    n = 0
    frames = doc["frames"]
    for frame in frames:
        if frame["cameraUS"] > deadline:
            break
        n += 1
    rows = frames[:n]
    # Conservar el control de recuento original si se incluye el archivo completo.
    count = doc["gaps"] if n == len(frames) else sum(frame["gap"] for frame in rows)
    samples = aux["samples"] if n == len(frames) else aux["samples"][:n]
    return {
        **doc,
        "frames": rows,
        "gaps": count,
        "auxiliary570": {**aux, "samples": samples},
    }


def _extend(doc, release, x):
    """Mismo criterio de integridad y mismas coordenadas que en la ventana original."""
    t, gaps, rgb = colors(doc)
    samples = doc["auxiliary570"]["samples"]
    n8 = int(np.searchsorted(t, release + 8_000_000, side="right"))
    require(len(t) == len(samples), "Faltan datos auxiliares")
    require(t[-1] >= release + 9_977_000 and not gaps.any(), "Cola incompleta")
    require(not any(r["issues"] for r in doc["frames"][n8:]), "Interrupción en la cola")
    settings = np.asarray([a.get("settings") for a in samples], float)
    require(
        settings.shape == (len(t), 6)
        and np.isfinite(settings).all()
        and np.all(abs(settings[:, :5]) <= 0.03)
        and np.all(abs(settings[:, 5]) <= 0.01),
        "Ajustes inestables en la cola",
    )
    lamp = np.asarray([a.get("torch") for a in samples], float)
    require(
        np.isfinite(lamp).all()
        and np.ptp(lamp) < 0.01
        and np.min(lamp) >= 0
        and np.max(lamp) <= 1,
        "Cambió la fuente de luz en la cola",
    )

    def nearest(axis, grid):
        j = np.searchsorted(axis, grid).clip(1, len(axis) - 1)
        k = j - (abs(axis[j - 1] - grid) < abs(axis[j] - grid))
        require(np.max(abs(axis[k] - grid)) <= 23000, "Hueco en la rejilla")
        return k

    before = nearest(
        t[:n8], np.r_[np.arange(20) * 100000, release + np.arange(81) * 100000]
    )
    after = nearest(t, release + np.arange(81, 101) * 100000)
    ids = np.r_[before, after]
    texture = np.asarray([samples[i]["texture"] for i in ids], float)
    require(
        texture.shape == (121, 21)
        and np.isfinite(texture).all()
        and np.isfinite(rgb[ids]).all(),
        "Textura o color incompletos en la cola",
    )
    # La interpolación del último ángulo disponible cambia si se añade una muestra
    # posterior. Se inmoviliza el prefijo obtenido con los datos disponibles a 8 s.
    prefix = integrate(t[:n8], samples[:n8])
    pose = integrate(t, samples)
    require(
        np.isfinite(prefix).all() == np.isfinite(pose).all(),
        "Se perdió el giro sincronizado en la cola",
    )
    pose[:n8] = prefix
    longer = features(rgb[ids], texture, pose[ids])
    if not np.array_equal(x, longer[:81]):
        raise RuntimeError("El prefijo del capturador cambió tras añadir la cola")
    return longer


def observe580(doc, release_us):
    """Devuelve matrices x de 8 s, largo de 10 s y diagnóstico de integridad.

    La referencia externa debe indicar el inicio de la retirada en microsegundos.
    Un fallo del tramo auxiliar nunca puede cambiar ni invalidar la primera matriz.
    """
    x = np.full((81, 60), np.nan, dtype=np.float32)
    longer = np.full((101, 60), np.nan, dtype=np.float32)
    meta = {"previo": None, "estado568": "incompleto", "reaparicionUS": None}
    try:
        require(
            type(release_us) is int and 2_000_000 <= release_us < 40_000_000,
            "Falta el inicio externo",
        )
        short = _clip(doc, release_us + 8_000_000)
        try:
            x, meta = observe(short, release_us)
        except ERRORS as exc:
            # Un sensor inválido no debe eliminar la línea de base 568 del comparador.
            meta["fallo"] = str(exc) or "Toma incompleta"
            t, gap, rgb = colors(short)
            base = measure(t, gap, rgb[:, :13, 0], rgb[:, 13:, 0], release_us)
            meta.update(
                previo=base["cruceOptico"],
                estado568=base["estado"],
                reaparicionUS=emergence(t, rgb),
            )
            return x, longer, meta
    except ERRORS as exc:
        meta["fallo"] = str(exc) or "Toma incompleta"
        return x, longer, meta
    try:
        longer = _extend(_clip(doc, release_us + 10_000_000), release_us, x)
    except ERRORS as exc:
        meta["falloLargo"] = str(exc) or "No se pudo confirmar la cola"
    return x, longer, meta


def _read(data):
    path, tr = data
    doc = json.loads((path / tr["file"]).read_text())
    x, longer, meta = observe580(doc, tr["releaseUS"])
    row = {
        "id": tr["file"],
        "grupo": tr["profile"],
        "caso": tr["kind"],
        "luz": tr["lamp"],
        "reposo": tr["rest"],
        "desfase": tr["lag"],
        "verdad": tr["d"] if tr["kind"] in ("llega", "neutra", "contaminada") else None,
        **meta,
    }
    return x, longer, row


def generate(root=WORK):
    bank = root / "nativo"
    trials = json.loads((bank / "pruebas.json").read_text())
    assert len(trials) == 328 and len({r["file"] for r in trials}) == 328
    assert len({r["profile"] for r in trials}) == 32
    assert set(bank.glob("*.json")) == {bank / r["file"] for r in trials} | {
        bank / "pruebas.json"
    }
    with ProcessPoolExecutor(4) as pool:
        x, longer, rows = zip(
            *pool.map(_read, [(bank, r) for r in trials], chunksize=4), strict=True
        )
    x, longer = np.stack(x), np.stack(longer)
    valid = np.isfinite(x).all((1, 2))
    complete = np.isfinite(longer).all((1, 2))
    assert np.array_equal(x[complete], longer[complete, :81])
    assert np.isnan(x[~valid]).all() and np.isnan(longer[~complete]).all()
    assert not (complete & ~valid).any()
    copies = 0
    for group in {r["grupo"] for r in rows}:
        indices = {r["caso"]: i for i, r in enumerate(rows) if r["grupo"] == group}
        assert len(indices) in (10, 11)
        if "copia" in indices:
            copies += 1
            i, j = indices["llega"], indices["copia"]
            assert (bank / rows[i]["id"]).read_bytes() == (
                bank / rows[j]["id"]
            ).read_bytes()
            assert np.array_equal(x[i], x[j], equal_nan=True)
            assert np.array_equal(longer[i], longer[j], equal_nan=True)
    assert copies == 8
    np.savez(root / "nativo_x.npz", x=x, largo=longer)
    (root / "nativo_y.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    print(
        f"Escenas {len(rows)} · prefijos válidos {valid.sum()} · colas válidas {complete.sum()} · copias exactas {copies}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base", nargs="?", type=Path, default=WORK)
    generate(parser.parse_args().base)
