"""Dos preguntas independientes en 169 zonas. Estimadores fijados a los 600 ms."""

from pathlib import Path
import numpy as np
import json, joblib
from extraer545 import WORK, SEEDS
from huella545 import probabilities, classes, locations

HERE = Path(__file__).resolve().parent
Z = HERE.parents[1] / "build/ciclos546"
GROUPS = {
    "entrena": SEEDS["fit"] + SEEDS["cal"][:72],
    "verifica": SEEDS["cal"][72:96],
    "ajuste": SEEDS["cal"][96:] + SEEDS["test"] + list(range(31091001, 31091065)),
    "examen": list(range(31092001, 31092097)),
    "replica": list(range(31093001, 31093065)),
    "ondas": list(range(31094001, 31094033)),
    "spatial": SEEDS["spatial"],
}
assert sum(map(len, GROUPS.values())) == len(set(sum(GROUPS.values(), [])))


def folder(s):
    if s < 31091001:
        return WORK
    if s < 31092001:
        return WORK / "replica"
    return Z / next(g for g in ("examen", "replica", "ondas") if s in GROUPS[g])


def data(s):
    with np.load(folder(s) / f"data/{s}.npz", allow_pickle=False) as f:
        return f["x"], f["raw"], f["desc"], json.loads(str(f["meta"]))


def targets(s, raw, meta):
    """Solo para entrenamiento o auditoría. Ninguna consulta durante predicción."""
    with np.load(Z / f"sil/{s}.npz") as z:
        occ = np.stack([classes(z["occlusion"], locations(m)) == 1 for m in meta])
    # Diferencia de la señal cromática temprana respecto a su gemelo sin respuesta.
    # Descartar pares con distinta localización o instante para no etiquetar desplazamientos.
    base = np.arange(9) % 3 + 6
    aligned = np.array(
        [
            np.linalg.norm(locations(r) - locations(meta[k]), axis=1).max() < 1.5
            and abs(r["onset"] - meta[k]["onset"]) < 0.04
            and abs(r["onset"] - r["pre"]) < 0.25
            for r, k in zip(meta, base)
        ]
    )
    b, g, r = np.log(raw[:, 9:12, :, :3].mean(1).clip(8)).transpose(2, 0, 1)
    response = (g + b) * 0.5 - r
    return occ, np.clip((response - response[base]) / 0.09, 0, 1), aligned


def optical(x, raw, desc):
    # Réplicas de color de la piel no ocluida, sin acceso al gemelo.
    early = raw[:, 5:12, :, :3].clip(8)
    shaft = x[:, 5:12, 75:99].reshape(len(x), 7, 8, 3).clip(8)
    delta = np.log(early) - np.median(np.log(shaft), 2, keepdims=True)
    return np.concatenate(
        [
            desc[:, :, [4, 6, 7, 8, 9, 10]],
            delta[:, 4:].mean(1),
            delta[:, 4:].mean(1) - delta[:, :3].mean(1),
            delta.std(1),
        ],
        2,
    )


def silhouette(desc):
    return desc[:, :, [0, 1, 2, 3, 4, 5, 6, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25]]


def fit():
    from sklearn.ensemble import ExtraTreesRegressor

    rows = []
    for s in GROUPS["spatial"]:
        x, raw, d, m = data(s)
        oc, a, good = targets(s, raw, m)
        rows.append((silhouette(d), oc, optical(x, raw, d)[good], a[good]))
    models = []
    for j in [0, 2]:
        xx, yy = [np.concatenate([r[k] for r in rows]) for k in [j, j + 1]]
        print(j, len(yy), yy.mean(), flush=True)
        model = ExtraTreesRegressor(
            n_estimators=64,
            min_samples_leaf=18,
            max_depth=12,
            max_features=0.65,
            n_jobs=3,
            random_state=546 + j,
        ).fit(xx.reshape(-1, xx.shape[-1]), yy.ravel())
        model.n_jobs = 1
        models.append(model)
    joblib.dump(models, Z / "mascaras.local", compress=2)


def load():
    prior = joblib.load(WORK / "spatial.local")
    prior.n_jobs = 1
    return prior, *joblib.load(Z / "mascaras.local")


def estimate(models, x, raw, d):
    p = probabilities(models[0], d)

    def apply(m, a):
        return m.predict(a.reshape(-1, a.shape[-1])).reshape(a.shape[:2]).astype("f")

    oc = apply(models[1], silhouette(d))
    bleached = apply(models[2], optical(x, raw, d))
    # Mismo conjunto de posiciones que la huella de 545. Nunca elegir en función del T90.
    outer, core = p.transpose(2, 0, 1)
    fixed = np.where(outer >= 0.60, outer * (0.5 + 0.5 * core), 0)
    return np.stack([oc, bleached, fixed], 2)


if __name__ == "__main__":
    fit()
