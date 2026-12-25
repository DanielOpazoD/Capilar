"""Decodificador de Señal 570. No abre imágenes ni comunica datos a ningún servicio."""

import argparse, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from serie564 import require, sensor
from anillo568 import measure
from observacion570 import WORK, features


def colors(doc):
    t, gap, central, _ = sensor(doc)
    require(
        doc["path"] == "camera" and len(doc.get("ringReferences", [])) == 8,
        "Faltan ocho testigos",
    )
    require(all(len(r.get("ring", [])) == 8 for r in doc["frames"]), "Falta un testigo")
    other = dict(
        doc,
        references=doc["ringReferences"] + [dict(state="missing", count=0)] * 5,
        frames=[
            dict(r, zones=r["ring"] + [dict(status="noReference")] * 5)
            for r in doc["frames"]
        ],
    )
    ring = sensor(other)[2][:, :8]
    return t, gap, np.concatenate([central, ring], axis=1)


def emergence(t, rgb):
    # Solo localiza la reaparición completa, que puede ir DESPUÉS del primer movimiento.
    ok = np.isfinite(rgb[:, :13, 0]).sum(1) >= 10
    hits = np.flatnonzero(np.diff(ok.astype(int)) == 1) + 1
    events = [
        i
        for i in hits
        if t[i] >= 2000000
        and i >= 12
        and not ok[i - 12 : i].any()
        and i + 6 <= len(t)
        and ok[i : i + 6].all()
    ]
    return int(t[events[0]]) if len(events) == 1 else None


def integrate(t, samples):
    bad = np.full((len(t), 2), np.nan)
    if not all(v.get("spin") for v in samples):
        return bad
    offsets = np.array([v["spin"]["offsetUS"] for v in samples])
    rates = np.asarray([v["spin"]["xyz"] for v in samples], dtype=float)
    if (
        offsets.dtype.kind != "i"
        or offsets.shape != t.shape
        or np.max(abs(offsets)) > 20000
        or rates.shape != (len(t), 3)
        or not np.isfinite(rates).all()
        or np.max(abs(rates)) > 40
    ):
        return bad
    stamps = t + offsets
    dt = np.diff(stamps) * 1e-6
    if not (np.all(dt > 0) and np.all(dt <= 0.06)):
        return bad
    # Usar tiempos de Core Motion. Sólo se integra una vez, también durante la oclusión.
    area = (rates[1:, :2] + rates[:-1, :2]) * dt[:, None] / 2
    ang = np.rad2deg(np.vstack((np.zeros(2), area.cumsum(axis=0))))
    return np.column_stack([np.interp(t, stamps, axis) for axis in ang.T])


def observe(doc, release=None):
    t, gap, rgb = colors(doc)
    aux = doc.get("auxiliary570", {})
    samples = aux.get("samples", [])
    require(len(t) == len(samples), "La señal necesita el módulo 570")
    visible = emergence(t, rgb)
    external = release is not None
    if not external:
        release = visible
    require(
        type(release) is int and release >= 2000000,
        "Se necesita una retirada identificable",
    )
    # No leer mediciones para el modelo posteriores al límite. Tampoco rellenar por extrapolación.
    stop = np.searchsorted(t, release + 8000000, side="right")
    t = t[:stop]
    samples = samples[:stop]
    legacy = measure(t, gap[:stop], rgb[:stop, :13, 0], rgb[:stop, 13:, 0], release)
    grid = np.r_[np.arange(20) * 100000, release + np.arange(81) * 100000]
    j = np.searchsorted(t, grid).clip(1, len(t) - 1)
    k = j - (abs(t[j - 1] - grid) < abs(t[j] - grid))
    require(
        max(abs(t[k] - grid)) <= 23000 and t[k[20]] >= release,
        "Serie corta o sin instante inicial",
    )
    require(
        not gap[:stop].any() and t[-1] >= release + 7977000, "Hueco en la observación"
    )
    require(
        not any(
            a["issues"]
            for a in doc["frames"][:stop]
            if a["cameraUS"] >= release or a["cameraUS"] < 2000000
        ),
        "Se perdió el seguimiento o el bloqueo",
    )
    settings = np.array([a.get("settings") for a in samples], float)
    require(
        settings.shape == (stop, 6)
        and np.isfinite(settings).all()
        and np.all(abs(settings[:, :5]) <= 0.03)
        and np.all(abs(settings[:, 5]) <= 0.01),
        "Configuración inestable",
    )
    torch = np.array([v.get("torch") for v in samples], float)
    require(
        np.isfinite(torch).all()
        and np.ptp(torch) < 0.01
        and min(torch) >= 0
        and max(torch) <= 1,
        "Cambió la fuente continua",
    )
    ratio = aux.get("ambientRatio")
    require((ratio is not None) == (torch[0] > 0), "Falta comparación de luz")
    rho = None
    if ratio is not None:
        r = np.array(ratio, float)
        require(
            r.shape == (21,) and np.isfinite(r).all() and ((r > 0) & (r < 1)).all(),
            "Sin ganancia estable en las 21 zonas",
        )
        rho = float(np.median(r))
    texture = np.asarray([a["texture"] for a in samples], float)
    require(
        texture.shape == (stop, 21)
        and np.isfinite(texture[k]).all()
        and np.isfinite(rgb[k]).all(),
        "Faltan color o textura en la misma zona",
    )
    pose = integrate(t, samples)
    x = features(rgb[k], texture[k], pose[k])
    meta = dict(
        origen="externo" if external else "reaparición",
        inicioUS=release,
        reaparicionUS=visible,
        giro=bool(np.isfinite(pose).all()),
        cocienteVerde=rho,
        previo=legacy["cruceOptico"],
        estado568=legacy["estado"],
    )
    return x, meta


def from_trial(tr):
    doc = json.loads((WORK / "swift574" / tr["file"]).read_text())
    t, gap, rgb = colors(doc)
    release = tr["releaseUS"]
    legacy = measure(t, gap, rgb[:, :13, 0], rgb[:, 13:, 0], release)
    row = dict(
        id=tr["file"],
        grupo=tr["profile"],
        caso=tr["kind"],
        luz=tr["lamp"],
        verdad=tr["d"] if tr["kind"] in ("llega", "neutra", "contaminada") else None,
        previo=legacy["cruceOptico"],
        estado568=legacy["estado"],
        reaparicionUS=emergence(t, rgb),
    )
    try:
        x, meta = observe(doc, release)
        row.update(meta)
    except ValueError as exc:
        row["fallo"] = str(exc)
        x = np.full((81, 60), np.nan, dtype="f")
    return x, row


def swift():
    plan = json.loads((WORK / "swift574/pruebas.json").read_text())
    with ProcessPoolExecutor(4) as pool:
        x, rows = zip(*pool.map(from_trial, plan, chunksize=4))
    np.savez(WORK / "swift_x.npz", x=x)
    (WORK / "swift_y.json").write_text(json.dumps(rows, allow_nan=False))
    print(len(rows), "exportaciones Swift")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--banco", action="store_true")
    p.add_argument("--archivo", type=Path)
    p.add_argument("--retirada-us", type=int)
    a = p.parse_args()
    if a.banco:
        return swift()
    if not a.archivo:
        p.error("Indica --archivo o --banco")
    result = dict(t90=None, uso="Solo diagnóstico técnico de captura directa")
    try:
        x, meta = observe(json.loads(a.archivo.read_text()), a.retirada_us)
        from inferir573 import infer
        from criterio573 import diagnose

        y = infer(x[None])
        result.update(meta)
        result.update(diagnose(x[None], y)[0])
        if a.retirada_us is None:
            result["aviso"] = (
                "El instante de reaparición puede ser posterior a la retirada. No usar como inicio confirmado."
            )
            result["candidato"] = None
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        OverflowError,
        AssertionError,
    ) as e:
        result["rechazo"] = str(e) or "Archivo no interpretable"
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
