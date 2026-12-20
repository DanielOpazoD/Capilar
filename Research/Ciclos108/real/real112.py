"""Transferencia exploratoria entre MP4 de desarrollo y dos tomas sin T90.

Nunca escribe datos por persona, imágenes, trazas ni rutas de entrada.
"""

from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import cv2 as cv
from bandas64 import band
from realismo78 import AXIS, REAL_D, TIP, local_frames, movies, track

BUILD = Path(__file__).resolve().parents[3] / "build"
DEV = BUILD / "ciclos96"
PUBLIC = "e96fac0639198166e312c90cea9b26bd75718cbe2999ab414b229cd46f6d8c0a"
SLOTS = (0, 2)
SOURCE = ("corto", "lento")
N = 24
Y, X = np.indices((2 * N, N))
X, Y = (X + 0.5) / N - 0.5, (Y + 0.5) / N
CENTER = 0.58
REF = 1.55
RADIUS = 0.22
# Las cuatro regiones son disjuntas y de superficie aproximadamente igual.
QUAD = (X > 0).astype(int) + 2 * (Y > CENTER)
MASK = (X**2 + (Y - CENTER)**2 <= RADIUS**2)
PROXIMAL = [(X**2 + (Y - level)**2 <= RADIUS**2) for level in (1.37, REF, 1.73)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def simulate():
    """Reconstruye solo la geometría de partida en los bancos históricos."""
    import peliculas82 as gen
    from sets96 import SETS
    from banco64 import geometry
    from banco67 import material
    from banco51 import transport

    gen.init()
    seeds = set()
    sums = set()
    for k in range(96, 101):
        root = DEV / str(k)
        gen.SETS = SETS[str(k)]
        for group, ids in gen.SETS.items():
            for seed in ids:
                assert seed not in seeds
                seeds.add(seed)
                records = json.loads((root / group / f"{seed}.json").read_text())
                series = gen.series(group, seed)
                for j, (r, h, _, _) in enumerate(series):
                    if j > max(SLOTS):
                        break
                    if j not in SLOTS:
                        continue
                    m = records[j]
                    assert (seed, j, r["key"], r["goal"], r["start"]) == (
                        m["seed"], m["index82"], m["key"], m["T"], m["start"])
                    path = root / group / "clips" / (m["key"] + ".mp4")
                    assert m["sha"] == digest(path) and m["sha"] not in sums
                    sums.add(m["sha"])
                    assert m["fps"] == 30 and m["release"] < 0.50
                    g = geometry(h, h.rest)
                    if g is not None:
                        support = band((h.owner == h.target).astype("f"), g["top"], g["v"],
                                       g["d"], N, 1.0, 2.0)
                        if any(support[region].mean() < 0.98 for region in (MASK, *PROXIMAL)):
                            yield seed, j, "fuera"
                            continue
                    if g is None:
                        yield seed, j, "sinGeometria"
                        continue
                    pos = material(h, r)[0]
                    np.testing.assert_allclose(
                        (pos + 0.5) * (48 / h.rest.shape[1], 80 / h.rest.shape[0]) - 0.5,
                        m["xy"], atol=0.002)
                    # Solo la pose inicial. El resto del seguimiento usa píxeles.
                    a = transport(r, 0.5)
                    v = a[:, :2] @ g["v"]
                    d = g["d"] * np.linalg.norm(v)
                    tip = a @ np.r_[g["top"], 1]
                    frames = movies(path, m["start"])
                    assert frames[0].shape[:2] == h.rest.shape[:2]
                    yield seed, j, profile(frames, tip, v / np.linalg.norm(v), d)
    assert len(seeds) == 240 and len(sums) == 480


def change(x):
    """Medias de tres observaciones separadas por 0,8 s."""
    return x[-3:].mean(axis=0) - x[:3].mean(axis=0)


def summarize(rgb, displacement, match, diameter):
    assert rgb.shape == (11, 2*N, N, 3)
    r, g, _ = rgb.astype(float).transpose(3, 0, 1, 2)
    # El logaritmo usa niveles decodificados, sin asumir linealidad del sensor.
    c = 100 * np.log((r + 1) / (g + 1))
    mean = c[:, MASK].mean(axis=1)
    prox = c[:, PROXIMAL[1]].mean(axis=1)
    alternatives = np.array([change(c[:, region]).mean() for region in PROXIMAL])
    zones = np.stack([c[:, MASK & (QUAD == i)].mean(axis=1) for i in range(4)], axis=1)
    return dict(
        diametroPx=diameter,
        rojoMedio=r[:, MASK].mean(),
        verdeMedio=g[:, MASK].mean(),
        rojo250Pct=100 * (r[:, MASK] >= 250).mean(),
        deltaVerde=change(g[:, MASK]).mean(),
        deltaColor=change(mean),
        deltaProximal=change(prox),
        diferencial=change(mean - prox),
        variacionReferencia=np.ptp(alternatives),
        medianaRojo250Pct=100 * np.median((r[:, MASK] >= 250).mean(axis=1)),
        dispersionCuadrantes=change(zones).std(),
        movimientoPct=100 * np.linalg.norm(displacement, axis=1).max(),
        correlacionMinima=match,
    )


def profile(frames, tip, v, d):
    shifts, match = track(frames, tip, v, d)
    scale = N / d
    assert 0 < scale <= 1
    rgb = []
    for s, im in zip(shifts, frames, strict=True):
        reduced = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
        top = (tip + s * d + 0.5) * scale - 0.5
        rgb.append(band(reduced, top, v, N, N, 1.0, 2.0)[..., ::-1])
    rgb = np.stack(rgb)
    return summarize(rgb, shifts, match, d)


def read_public(path, offset=0, move=0):
    assert digest(path) == PUBLIC
    # Revisión manual del primer avance de la lámina. Índices desde cero.
    frames = movies(path, (367 + offset) / 30)
    assert frames[0].shape == (1080, 1920, 3)
    v = np.array([0.11, 1.0]) / np.hypot(0.11, 1)
    return profile(frames, np.array([942., 252.]) + move * 80 * v, v, 80.)


def read_local(path, move=0):
    frames, _ = local_frames(path)
    return profile(frames, (TIP + 0.5) * 4 - 0.5 + move * REAL_D * 4 * AXIS,
                   AXIS, REAL_D * 4)


def group_stats(profiles):
    assert profiles
    return {key: [round(float(x), 4) for x in
                  np.quantile([s[key] for s in profiles], [0., 0.1, 0.5, 0.9, 1.])]
            for key in profiles[0]}


def initial_gate(path):
    """Solo las dos primeras etapas del lector histórico, sin estimar tiempos."""
    from reposo69 import decode, segment
    try:
        result = segment(*decode(path))
    except ValueError as error:
        if "video vertical" in str(error):
            return "formato no vertical"
        raise
    return result if isinstance(result, str) else "pasa segmentación"


def run(public, local):
    pairs = {j: {} for j in SLOTS}
    for seed, j, stats in simulate():
        assert seed not in pairs[j]
        pairs[j][seed] = stats
    assert pairs[0].keys() == pairs[2].keys() and len(pairs[0]) == 240
    keep = [seed for seed in pairs[0] if all(isinstance(pairs[j][seed], dict) for j in SLOTS)]
    groups = {j: [pairs[j][s] for s in keep] for j in SLOTS}
    output = {"cuantiles": [0, 10, 50, 90, 100], "historico": {}}
    for j, name in zip(SLOTS, SOURCE, strict=True):
        output["historico"][name] = dict(
            n=len(groups[j]), excluidos=240 - len(groups[j]),
            sinGeometria=sum(a == "sinGeometria" for a in pairs[j].values()),
            fuera=sum(a == "fuera" for a in pairs[j].values()),
            valores=group_stats(groups[j]))
    if public:
        output["publico"] = read_public(public)
        output["entradaPublico"] = initial_gate(public)
        output["sensibilidadPublico"] = group_stats(
            [read_public(public, off, move) for off in (-3, 0, 3) for move in (-0.1, 0, 0.1)])
    if local:
        output["local"] = read_local(local)
        output["entradaLocal"] = initial_gate(local)
        output["sensibilidadLocal"] = group_stats(
            [read_local(local, move) for move in (-0.1, 0, 0.1)])
    for sample in ("publico", "local"):
        if sample not in output:
            continue
        output["percentiles" + sample.title()] = {
            name: {key: round(100 * np.mean([s[key] <= x for s in groups[j]]), 1)
                   for key, x in output[sample].items()}
            for j, name in zip(SLOTS, SOURCE, strict=True)}
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path)
    parser.add_argument("--local", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise ValueError("Son necesarias las comprobaciones de integridad")
    print(json.dumps(run(args.public, args.local), indent=2, allow_nan=False))
