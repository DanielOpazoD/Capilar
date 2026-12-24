"""Errores pareados de localización y registro de 16 escenas de desarrollo 454."""

import json
from pathlib import Path

import cv2 as cv
import numpy as np

import banco454
import textura71 as old
from rastreo459 import INNER, K, SIZE, TIMES, norm, register
from mapa459 import WORK


def legacy(rest, frames, center, priors):
    # Usar la corrección de relieve 71 con los mismos instantes y anillos de 459.
    def gray(a):
        return old.relief(cv.cvtColor(a.astype("f"), cv.COLOR_GRAY2BGR))

    tpl = gray(rest)
    base = center + INNER
    x = tpl.astype("f")
    var = cv.boxFilter(x * x, -1, (13, 13)) - cv.boxFilter(x, -1, (13, 13)) ** 2
    detail = np.sqrt(np.maximum(old.patch(var, base), 0))
    return np.stack(
        [
            old.register(tpl, gray(im), base, p, detail / (4 + detail))[0]
            for im, p in zip(frames, priors, strict=True)
        ]
    )


def consensus459(priors, new, support):
    # Exploratorio. Devolver el centro 67 a las coordenadas de reposo y
    # escoger UNA corrección robusta para la toma completa.
    c = new[:, 0]
    design = np.linalg.pinv(INNER)
    mat = design @ (new - c[:, None])
    keep = (support.sum(1) >= 7) & (np.linalg.det(mat) > 0.5)
    if keep.sum() < 4:
        return c
    delta = priors[keep, 0] - c[keep]
    offsets = np.einsum("ni,nij->nj", delta, np.linalg.inv(mat[keep]))
    u = np.median(offsets, axis=0)
    anchor = u / (1 + (norm(u) / 5) ** 2)
    return c + anchor @ mat


def compare(data):
    rest = data["rest"]
    frames = data["frames"]
    center = data["center"]
    path = data["trajectory"]
    priors = data["centers"][:, None] + INNER
    assert path.shape == (len(TIMES), 2 * K, 2)
    tracks = [register(rest, im, center) for im in frames]
    new = np.stack([p["xy"] for p in tracks])
    support = np.stack([p["valid"] for p in tracks])
    base = legacy(rest, frames, center, priors)
    fused = consensus459(priors, new, support)
    return dict(
        tejido={
            k: norm(v - path[:, :K])
            for k, v in zip(
                ["traslacion67", "relieve71", "registro459"], [priors, base, new]
            )
        },
        origen={
            k: norm(v[:, 0] - path[:, 0])
            for k, v in zip(
                ["centro67", "relieve71", "registro459"], [priors, base, new]
            )
        },
        objetivo={
            "centro67": norm(priors[:, 0] - path[:, K]),
            "relieve71": norm(base[:, 0] - path[:, K]),
            "registro459": norm(new[:, 0] - path[:, K]),
            "fusionExploratoria": norm(fused - path[:, K]),
        },
        valid=support,
        initial=float(norm(center - data["atlas"][0])),
        true_motion=float(norm(path[:, 0] - center).mean()),
        maxerr=float(data["maxerr"]),
        discrepancy=float(norm(new[:, 0] - priors[:, 0]).mean()),
    )


def perturb(seed, data):
    # Transformaciones externas al simulador, con cambios opacos o translúcidos.
    rng = np.random.default_rng([459, seed])
    rest = data["rest"]
    c = data["center"].astype(float)
    rows = []
    for j in range(20):
        angle = rng.uniform(-0.1, 0.1)
        rot = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )
        mat = rot @ np.array(
            [
                [rng.uniform(0.9, 1.1), rng.uniform(-0.12, 0.12)],
                [0, rng.uniform(0.93, 1.07)],
            ]
        )
        loc = c + rng.uniform(-9, 9, 2)
        dst = INNER @ mat.T + loc
        warp = np.column_stack([mat, loc - mat @ c])
        src = cv.warpAffine(rest, warp, SIZE, borderMode=cv.BORDER_REFLECT_101)
        src = np.clip(src.astype(int) + rng.integers(-10, 11), 0, 255).astype("u1")
        for name, alpha in [("libre", 0.0), ("opaca", 1.0), ("translucida", 0.4)]:
            p = loc + rng.uniform(-5, 5, 2)
            y, x = np.ogrid[: SIZE[1], : SIZE[0]]
            mask = (x - p[0]) ** 2 + (y - p[1]) ** 2 <= 8**2
            frame = src.copy()
            frame[mask] = np.rint(
                (1 - alpha) * frame[mask] + alpha * (32 if j % 2 == 0 else 238)
            ).astype("u1")
            hidden = (norm(dst - p) <= 8) & (alpha > 0)
            result = register(rest, frame, c)
            accepted = result["valid"]
            error = norm(result["xy"] - dst)
            rows.append((name, accepted, hidden, error))
    return rows


def round4(x):
    return round(float(x), 4)


def stats(e):
    a = np.concatenate([x.reshape(-1) for x in e])
    return dict(
        n=len(a),
        media=round4(a.mean()),
        mediana=round4(np.median(a)),
        p90=round4(np.quantile(a, 0.9)),
        mayor2px=int((a > 2.0).sum()),
    )


def metrics(rows):
    out = {}
    for area in ("tejido", "origen", "objetivo"):
        valid = [r["valid"] if area == "tejido" else r["valid"][:, 0] for r in rows]
        out[area] = {}
        for method in rows[0][area]:
            errors = [r[area][method] for r in rows]
            common = [e[m] for e, m in zip(errors, valid)]
            out[area][method] = dict(todos=stats(errors), comunes=stats(common))
    return out


def masks(rows):
    out = {}
    for name in sorted(set(r[0] for r in rows)):
        values = [r[1:] for r in rows if r[0] == name]
        ok, h, e = map(np.stack, zip(*values))
        out[name] = dict(
            ocultos=int(h.sum()),
            ocultosAdmitidos=int((ok & h).sum()),
            visibles=int((~h).sum()),
            visiblesAdmitidos=stats([e[ok & ~h]]),
        )
    return out


def main():
    cv.setNumThreads(1)
    results = []
    artificial = []
    seeds = {}
    for seed in banco454.GROUPS["desarrollo"]:
        with np.load(WORK / "track" / f"{seed}.npz", allow_pickle=False) as data:
            r = compare(data)
            results.append(r)
            artificial.extend(perturb(seed, data))
            seeds[seed] = dict(
                errorInicial=round4(r["initial"]),
                movimientoReal=round4(r["true_motion"]),
                discrepancia=round4(r["discrepancy"]),
                zonasAdmitidas=int(r["valid"].sum()),
                origen={k: round4(x.mean()) for k, x in r["origen"].items()},
                objetivo={k: round4(x.mean()) for k, x in r["objetivo"].items()},
            )
    out = dict(
        banco="454 desarrollo, RGB, llega",
        resolucion=SIZE,
        tiempos=TIMES.tolist(),
        maxResiduoInversionNativo=round4(max(r["maxerr"] for r in results)),
        resultados=metrics(results),
        perturbaciones=masks(artificial),
        porMano=seeds,
    )
    print(json.dumps(out["resultados"]), flush=True)
    print(json.dumps(out["perturbaciones"]), flush=True)
    Path(__file__).with_name("Resultados459.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
