"""Control en unidades de señal. Evaluar el cruce bajo cambios de luz y movimiento observados en desarrollo."""

from rutas270 import ROOT, T, BUILD, LAST, write
import numpy as np
from reticula264 import labels
from contrafactual254 import signals
from cola266 import signals as independent
from sklearn.metrics import roc_auc_score


def series(x, obs):
    skin = signals(x).astype(float)
    stim = skin[:, :3].mean(1)
    norm = skin / np.hypot(0.1, stim[:, None, :])
    zones = independent(obs)
    center = np.median(zones, 2)
    mad = np.median(abs(zones - center[:, :, None]), 2)
    # Esta escala cambia conjuntamente al mover el sensor o la fuente de luz.
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)
    rg = ref[:, :, :, 1] - ref[:, :, :, 0]
    witness = np.concatenate([rg, ref[:, :, :, 1], ref[:, :, :, 4]], 2)
    return np.concatenate([norm, center, mad, witness], 2)


def block(x):
    # 9 bloques de un segundo conservan la tendencia y los cambios persistentes.
    y = x[:, 2:].reshape(len(x), 9, 4, -1)
    blocks = y.mean(2)
    within = np.diff(y, axis=2).std(2)
    # Probar también la elección de referencia con los controles cercanos y distantes.
    return np.column_stack(
        [blocks.reshape(len(x), -1), within.mean(1), within[:, -3:].mean(1)]
    )


def fit(x, y, p):
    mu, sd = x.mean(0), x.std(0).clip(0.003)
    a = ((x - mu) / sd).clip(-4, 4)
    b = np.column_stack([a, np.ones(len(a))])
    # Estimar el residuo y no descontar la incertidumbre por el número de zonas.
    mask = y[:, :4].mean(1) > 0.25
    ww = np.where(mask, 1.0, 0.12)
    mat = (b.T * ww) @ b
    rhs = (b.T * ww) @ y
    r0 = p[:, [0, 1, 4, 5]].ravel()
    r1 = p[:, [2, 3, 6, 7]].ravel()
    m0 = p[:, :4].ravel()
    m1 = p[:, 4:].ravel()
    i = p[:, ::2].ravel()
    j = p[:, 1::2].ravel()
    for u, v, scale in [(r0, r1, 0.75), (m0, m1, 0.75), (i, j, 3.0)]:
        delta = b[u] - b[v]
        mat += scale * delta.T @ delta
        rhs += scale * delta.T @ (y[u] - y[v])
    mat += np.eye(len(mat)) * len(x) * 0.014
    beta = np.linalg.solve(mat, rhs)
    # Intervenciones adquiridas por pares. Conservar todos los errores comunes,
    # incluso aquellos no detectados por la dispersión entre canales.
    resp = b @ beta
    delt = np.vstack([resp[r0] - resp[r1], resp[m0] - resp[m1]])
    nuisance = np.concatenate([a[r0] - a[r1], a[m0] - a[m1]])
    cov = np.cov(nuisance.T)
    # Solo se interviene en direcciones originadas por cambios ópticos en entrenamiento.
    tmp = np.linalg.cholesky(cov + 0.03 * np.eye(len(cov)))
    n = len(x)
    radius = np.sqrt(np.sum((np.linalg.solve(tmp, a.T).T) ** 2, 1) / a.shape[1])
    # Dos signos de cada dirección de error compartido
    w, u = np.linalg.eigh(delt.T @ delt / len(delt))
    perturbations = u[:, -5:].T * np.sqrt(w[-5:, None])
    return dict(
        mu=mu,
        sd=sd,
        beta=beta,
        perturb=perturbations,
        inv=np.linalg.inv(tmp),
        scale=np.quantile(radius, 0.95),
    )


TIME = 0.5 + np.arange(38) * 0.25


def info(x, m):
    z = ((x - m["mu"]) / m["sd"]).clip(-4, 4)
    residual = z @ m["beta"][:-1] + m["beta"][-1]
    # Dos mitades consecutivas de la cola. Perturbar ambas con la misma dirección.
    u = residual[:, -6:].reshape(len(x), 2, 3).mean(2)
    v = m["perturb"][:, -6:].reshape(-1, 2, 3).mean(2)
    shift = np.sqrt((v * v).sum(0))
    worst = (u + shift).max(1)
    radius = np.sqrt(np.mean((z @ m["inv"].T) ** 2, 1)) / m["scale"]
    slope = (residual[:, -12:-6].mean(1) - residual[:, -6:].mean(1)) / 1.5
    rough = np.std(np.diff(residual[:, -12:], axis=1), 1)
    return residual, np.column_stack([u, worst, radius, slope, rough])


def predict(x, obs, m):
    return info(block(series(x, obs)), m)


def learn():
    results = {}
    for label in ("train", "validation", "dev"):
        y = labels(label).astype(float)
        with np.load(BUILD / "ciclos258" / (label + ".npz")) as d:
            x = d["profile"]
            p = d["pairs"]
            t = d["target"]
        obs = np.load(LAST / (label + "266.npy"))
        xx = block(series(x, obs))
        if label == "train":
            model = fit(xx, y, p)
            np.savez(ROOT / "Optica274.npz", **model)
        res, summary = info(xx, model)
        np.savez(T / (label + "274.npz"), res=res, opt=summary)
        i = p[:, ::2].ravel()
        j = p[:, 1::2].ravel()
        near = (y[j].min(1) > 0.1) & (y[j].min(1) <= 0.11)
        center = np.median(obs[:, -6:, :, 2].mean(1), 1)
        actual = y[:, -6:].mean(1)
        valid = np.isfinite(t)
        out = {}
        for name, score in [
            ("266", center),
            ("274", res[:, -6:].mean(1)),
            ("stress", summary[:, 2]),
        ]:
            error = score - actual
            hi = score < 0.1
            out[name] = dict(
                auc=float(roc_auc_score(valid, -score)),
                n=len(score),
                highHit=int((valid & hi).sum()),
                highControl=int((~valid & hi).sum()),
                order=float((score[i] < score[j]).mean()),
                hard=int(near.sum()),
                orderHard=float((score[i[near]] < score[j[near]]).mean()),
                mae=float(abs(error[p.ravel()]).mean()),
                falseNear=int(hi[j[near]].sum()),
                hitNear=int(hi[i[near]].sum()),
            )
        print(label, out, flush=True)
        results[label] = out
    write(ROOT / "Observacion.json", results)


if __name__ == "__main__":
    learn()
