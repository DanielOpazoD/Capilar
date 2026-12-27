"""Auditoría pareada de 674. El simulador aporta los descriptores tras la lectura."""

import csv

import numpy as np
from banco630 import field

from banco671 import WORK

KEYS = ("f", "g", "c", "t", "old", "new")
CAMERAS = ("base", "tono", "deriva")


def pairs(arrays):
    f, g, c, t, old, new = arrays
    if not np.array_equal(np.isfinite(old), np.isfinite(new)):
        raise ValueError("Las admisiones de los lectores cambiaron")
    keep = c != "nueva"
    if not np.isin(c[keep], CAMERAS).all():
        raise ValueError("Condición de cámara desconocida")
    families = np.unique(f[keep])
    stacks = []
    for cam in CAMERAS:
        select = c == cam
        ix = np.flatnonzero(select & (t <= 8))
        ix = ix[np.argsort(f[ix])]
        if not np.array_equal(f[ix], families):
            raise ValueError("Llegada ausente o repetida")

        # Las seis filas de control no necesitan estar en el mismo orden.
        def counts(section, select=select):
            valid = select & section
            counts = np.bincount(np.searchsorted(families, f[valid]), minlength=len(families))
            hits = np.bincount(
                np.searchsorted(families, f[valid & np.isfinite(new)]),
                minlength=len(families),
            )
            return counts, hits

        n, alarms = counts(np.isposinf(t))
        m, early = counts(np.isfinite(t) & (t > 8))
        if not (np.all(n == 6) and np.all(m == 1)):
            raise ValueError("Faltan controles o cruces tardíos")
        stacks.append((g[ix], t[ix], old[ix], new[ix], alarms, early))
    groups, truth, before, after, fp, early = (
        np.column_stack(x) for x in zip(*stacks, strict=True)
    )
    if (groups != groups[:, :1]).any() or (truth != truth[:, :1]).any():
        raise ValueError("El origen o el T90 cambió entre exposiciones")
    return families, groups[:, 0], truth[:, 0], before, after, fp, early


def strata(families, group, truth):
    meta = [field(int(seed))[1] for seed in families]
    scale = np.array([v["escala"] for v in meta])
    yield "total", truth > 0
    yield "6a8", truth >= 6
    yield "7.5a8", truth >= 7.5
    for label in np.unique(group):
        yield label, group == label
    yield "baja", scale < 0.35
    yield "media", (scale >= 0.35) & (scale < 0.60)
    yield "alta", scale >= 0.60
    for key in ["perfil", "espectro", "transitoria"]:
        values = np.array([v[key] for v in meta])
        for label in np.unique(values):
            yield f"{key}_{label}", values == label


def describe(cohort, data):
    families, group, t, old, new, fp, early = pairs(data)
    valid = np.isfinite(new)
    for name, sel in strata(families, group, t):
        for i, cam in enumerate(CAMERAS[1:], start=1):
            base, alt = valid[sel, 0], valid[sel, i]
            both = sel & valid[:, 0] & valid[:, i]

            def discrepancy(values, both=both, i=i):
                delta = abs(values[both, 0] - values[both, i])
                return round(float(delta.mean()), 6) if delta.size else None

            yield {
                "estudio": cohort,
                "grupo": name,
                "efecto": cam,
                "familias": int(sel.sum()),
                "base": int(base.sum()),
                "otra": int(alt.sum()),
                "ambas": int(both.sum()),
                "perdidas": int((base & ~alt).sum()),
                "ganadas": int((~base & alt).sum()),
                "ninguna": int((~base & ~alt).sum()),
                "distancia663C_s": discrepancy(old),
                "distancia674_s": discrepancy(new),
                "fpBase": int(fp[sel, 0].sum()),
                "fpOtra": int(fp[sel, i].sum()),
                "anticipadasBase": int(early[sel, 0].sum()),
                "anticipadasOtra": int(early[sel, i].sum()),
            }


def run():
    rows, studies = [], []
    for label, filename in [
        ("examen", "examen674.npz"),
        ("replica", "replica674/valores.npz"),
    ]:
        with np.load(WORK / filename, allow_pickle=False) as d:
            data = tuple(d[k] for k in KEYS)
        rows.extend(describe(label, data))
        studies.append(data)
    if np.intersect1d(studies[0][0], studies[1][0]).size:
        raise ValueError("Familias repetidas entre estudios")
    combined = tuple(np.concatenate(xs) for xs in zip(*studies, strict=True))
    rows.extend(describe("conjunto", combined))
    with (WORK / "Deriva675.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    run()
