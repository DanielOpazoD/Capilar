"""Explica la entrada del lector en CPU. No estima duración de relleno ni autoriza lecturas."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from inferir67 import load, run, torch
from inicio78 import onset
from reposo69 import END, at, decode, energy, first_two, points, segment


@lru_cache(maxsize=1)
def trackers():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return [load(k, "cpu") for k in range(3)]


def original(t, x):
    """Reutiliza el segmentador exacto y, cuando procede, las pruebas de visibilidad."""
    seg = segment(t, x)
    details = dict(etapa="segmentación", motivo=seg if isinstance(seg, str) else None)
    if not isinstance(seg, str):
        z, q = run(trackers(), x[seg["ids"]][None])
        result = points(t, x, seg, z[0], q[0])
        details.update(
            etapa="seguimiento",
            motivo=result if isinstance(result, str) else "perfil disponible",
        )
    # Reproducir la puerta de dos transiciones para explicar el rechazo sin alterar el lector.
    if t[-1] < 2.25:
        return details
    k = at(t, np.arange(0, min(30.1, t[-1]), 0.10))
    u = t[k]
    y = x[k].astype("f")
    drift = energy(y - np.median(y[:5], axis=0))
    cut = max(4.0, float(np.max(drift[:5])) * 2.8)
    i = first_two(drift, cut, u >= 0.5)
    if i is None:
        return details
    details["entradaPresupuestaS"] = float(u[i])
    if u[i] < 0.92 or u[i] + 1.3 > t[-1]:
        return details
    mid = (u >= u[i] + 0.50) & (u <= u[i] + 0.97)
    hold = np.median(y[mid], axis=0)
    contrast = float(energy((hold - np.median(y[:5], axis=0))[None])[0])
    if contrast < max(6.0, 1.45 * cut):
        return details
    gap = energy(y - hold)
    a = max(3.0, 0.125 * contrast, 2.3 * float(np.max(gap[mid])))
    step = np.r_[0.0, energy(y[1:] - y[:-1])]
    scan = u > u[i] + 1.02
    j = first_two(gap, a, scan & (step > max(3.0, 0.14 * contrast)))
    details.update(
        presionPresupuestaS=[float(u[mid][0]), float(u[mid][-1])],
        buscaSalidaDespuesS=float(u[i] + 1.02),
        umbralCambio=a,
        maxCambio=float(gap[scan].max()) if scan.any() else None,
        segundoCambioS=None if j is None else float(u[j]),
        faltanCuatroPasos=j is not None and j + 4 >= len(u),
    )
    return details


def visibility(t, x):
    """Tres desfases a 4 Hz. En cada red se promedian las 13 zonas del rastreador."""
    times, values = [], []
    for phase in (0.0, 1 / 12, 2 / 12):
        k = at(t, np.arange(phase, t[-1], 0.25))
        if not len(k):
            continue
        z, _ = run(trackers(), x[k][None])
        times.extend(t[k])
        values.extend(z[0, ..., 2].mean(-1).T)
    order = np.argsort(times)
    return np.asarray(times)[order], np.asarray(values)[order]


def change(x):
    """Cambio de los cinco mosaicos más activos, como en inicio78."""
    y = np.diff(x.astype("f"), axis=0)
    y -= y.mean((1, 2), keepdims=True)
    sq = np.minimum(y * y, 100**2).mean(axis=3)
    grid = sq.reshape(-1, 8, 10, 6, 8).mean((2, 4)).reshape(len(sq), -1)
    return np.sqrt(np.sort(grid, axis=1)[:, -5:].mean(1))


def peaks(t, x):
    # No se presupone que la primera transición sea la entrada ni que haya solo una.
    d = change(x)
    floor = np.median(d)
    mad = 1.48 * np.median(abs(d - floor))
    threshold = max(6.0, 2.7 * floor, floor + 5 * mad)
    found = []
    for peak in np.argsort(-d):
        if d[peak] < threshold or len(found) >= 12:
            break
        if (
            t[peak] < 0.22
            or t[-1] - t[peak] < 0.18
            or any(abs(t[peak] - t[j]) < 0.55 for j in found)
        ):
            continue
        found.append(peak)
    for peak in sorted(found):
        j = peak
        edge = max(1.8, floor + 3 * mad, floor + 0.10 * (d[peak] - floor))
        while j > 1 and t[peak] - t[j] < 0.5 and max(d[j - 2 : j]) > edge:
            j -= 1
        if j > 2:
            yield j, peak


def optical(a, b):
    return cv.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 11, 3, 5, 1.1, 0)


def relative_motion(t, x, j, peak):
    """Descartar vectores sin correspondencia, especialmente al revelarse una superficie."""
    grid = np.indices(x.shape[1:3])[::-1].transpose(1, 2, 0).astype("f")
    support = []
    examined = 0
    for i in np.flatnonzero(
        (t[:-1] >= max(t[peak] - 0.25, t[j])) & (t[:-1] < t[peak] + 0.25)
    ):
        examined += 1
        a, b = [cv.cvtColor(z, cv.COLOR_BGR2GRAY) for z in x[i : i + 2]]
        field = optical(a, b)
        common = np.median(field, axis=(0, 1))
        d = field - common
        mag = np.linalg.norm(d, axis=-1)
        # Coherencia de ida y vuelta. Los píxeles recién visibles carecen de pareja.
        destination = grid + field
        inside = ((destination >= 0) & (destination <= [47, 79])).all(axis=-1)
        inverse = cv.remap(optical(b, a), destination, None, cv.INTER_LINEAR)
        matched = np.linalg.norm(inverse + field, axis=-1) < 0.45 + 0.18 * mag
        pixels = (mag >= np.percentile(mag, 95)) & inside & matched
        if pixels.sum() < 30:
            continue
        velocity = d[pixels].mean(axis=0)
        speed = np.linalg.norm(velocity)
        coherence = speed / max(0.001, mag[pixels].mean())
        if (
            speed < 0.45
            or coherence < 0.5
            or speed < 1.4 * np.linalg.norm(common)
            or speed < 3 * np.median(mag)
        ):
            continue
        pos = grid[pixels].mean(axis=0) - [23.5, 39.5]
        radial = (
            float(pos @ velocity / max(0.001, speed * np.linalg.norm(pos)))
            if np.linalg.norm(pos) > 4
            else 0.0
        )
        support.append((i, radial, float(speed), float(np.linalg.norm(common))))
    local = len(support) >= 2
    outward = sum(a >= 0.35 for _, a, _, _ in support)
    inward = sum(a <= -0.35 for _, a, _, _ in support)
    direction = "indeterminada"
    if outward >= 2 and outward > 2 * inward:
        direction = "hacia borde"
    elif inward >= 2 and inward > 2 * outward:
        direction = "hacia centro"
    return dict(
        local=local,
        direccion=direction,
        pasos=examined,
        respaldados=len(support),
        alBorde=outward,
        alCentro=inward,
        primerPasoS=float(t[support[0][0]]) if local else None,
        medianaRelativaPx=float(np.median([a[2] for a in support])) if local else None,
        medianaComunPx=float(np.median([a[3] for a in support])) if local else None,
    )


def event_list(t, x, u, v):
    events = []
    for j, k in peaks(t, x):
        when = t[j]
        before = (u >= when - 0.60) & (u <= when + 0.015)
        after = (u >= t[k] + 0.10) & (u < t[k] + 0.56)
        if min(before.sum(), after.sum()) < 2:
            continue
        pre = np.median(v[before], axis=0)
        post = np.median(v[after], axis=0)
        votes = int(
            np.count_nonzero((pre < 0.55) & (post > 0.55) & (post - pre > 0.25))
        )
        inverse = int(
            np.count_nonzero((pre > 0.55) & (post < 0.55) & (pre - post > 0.25))
        )
        change_type = "incierto"
        if votes >= 2:
            change_type = "aumenta"
        elif inverse >= 2:
            change_type = "disminuye"
        flow = relative_motion(t, x, j, k)
        events.append(
            dict(
                inicioMovimientoS=float(when),
                picoS=float(t[k]),
                visibilidad=change_type,
                antes=float(np.median(pre)),
                despues=float(np.median(post)),
                votosApertura=votes,
                flujo=flow,
            )
        )
    return events


def diagnose(t, x):
    """Entrada exclusivamente audiovisual. Los metadatos del simulador quedan fuera."""
    t = np.asarray(t, dtype=float) - t[0]
    if len(t) < 8 or not np.isfinite(t).all() or (np.diff(t) <= 0).any():
        raise ValueError("Marcas insuficientes o no crecientes")
    original_result = original(t, x)
    u, v = visibility(t, x)
    initial = np.median(v[u <= 0.42], axis=0)
    stable_visible = bool(np.count_nonzero(initial > 0.55) >= 2)
    events = event_list(t, x, u, v)
    visible = [e for e in events if e["visibilidad"] == "aumenta"]
    outward = [e for e in events if e["flujo"]["direccion"] == "hacia borde"]
    joint = [
        e
        for e in visible
        if e["flujo"]["local"] and e["flujo"]["direccion"] != "hacia centro"
    ]

    def unique(a):
        return a[0]["inicioMovimientoS"] if len(a) == 1 else None

    prior = onset(t, x)
    possible = unique(joint)
    rested = (
        "referencia inicial por verificar"
        if stable_visible
        else "sin evidencia de reposo descubierto al inicio"
    )
    if original_result["motivo"] == "reposo oculto":
        rested = "reposo oculto según rastreador"
    if original_result["motivo"] == "perfil disponible":
        rested = "referencia aceptada por rastreador"
    too_short = bool(t[-1] + 1e-6 < END)
    post = None
    retention = None
    if possible is not None:
        post = float(t[-1] - possible)
        follow = u > possible + 0.5
        if follow.any():
            retention = float(np.mean(np.median(v[follow], axis=1) > 0.55))
    cause = "sin movimiento local de apertura corroborado"
    if possible is not None:
        cause = "movimiento local compatible con retirada"
    elif len(joint) > 1:
        cause = "varios movimientos de apertura posibles"
    elif visible:
        cause = "aumenta visibilidad sin corroboración de salida"
    elif outward:
        cause = "movimiento al borde sin apertura corroborada"
    return dict(
        experimental=True,
        duracionObservadaS=float(t[-1]),
        muestras=len(t),
        lector=original_result,
        reposo=rested,
        visibilidadInicial=float(np.median(initial)),
        interpretacionMovimiento=cause,
        ventanas=dict(
            requisitoPosteriorS=END,
            duracionTotalInsuficiente=too_short,
            disponibleTrasCandidatoS=post,
            posteriorInsuficiente=None if post is None else post + 1e-6 < END,
            fraccionVisibleDesdeMedioSegundo=retention,
            intervaloMaximoS=float(np.diff(t).max()),
        ),
        movimientos=events,
        candidatosMovimientoS=dict(
            anterior78=prior,
            flujo=unique(outward),
            visibilidad=unique(visible),
            conjunto=possible,
            primerPasoConjunto=joint[0]["flujo"]["primerPasoS"]
            if len(joint) == 1
            else None,
        ),
        aviso="Los indicios de movimiento no identifican por sí solos el tejido, la maniobra ni su inicio exacto. Ninguna cifra mide el relleno.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivos", nargs="+", type=Path)
    for j, path in enumerate(parser.parse_args().archivos, 1):
        try:
            if not path.is_file():
                raise ValueError("Archivo no encontrado")
            data = diagnose(*decode(path))
        except ValueError as exc:
            data = {"error": str(exc)}
        print(json.dumps(dict(toma=j, **data), ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
