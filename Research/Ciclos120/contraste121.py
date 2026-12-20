"""Control lineal y de error común. Ajustar sólo con las etiquetas históricas de entrenamiento."""

from residual120 import *


def regions(x):
    return x[:, :, 133:172].reshape(len(x), 38, 13, 3)


def features(x):
    region = regions(x)
    context = x[:, :, 192:].reshape(len(x), 38, 13, 4)
    global_color = region.mean(2, keepdims=True)
    ring = x[:, :, 178:181]
    shaft = x[:, :, 185:188]
    broad = np.concatenate(
        [
            global_color[:, :, 0],
            region.std(2),
            x[:, :, 172:175],
            ring,
            shaft,
            ring - shaft,
        ],
        axis=-1,
    )
    return np.concatenate(
        [
            region,
            context,
            region - global_color,
            np.broadcast_to(broad[:, :, None, :], (*region.shape[:3], broad.shape[-1])),
        ],
        axis=-1,
    )


def fit():
    with np.load(CACHE / "122/banco122.npz") as f:
        x = f["entrena_x"]
        y = f["entrena_label"][:, 44:].reshape(len(x), 38, 13, 3)
    a = b = 0
    for j in range(0, len(x), 96):
        u = features(x[j : j + 96]).astype(float)
        u = u.reshape(-1, u.shape[-1])
        v = y[j : j + 96].reshape(-1, 3).astype(float)
        # Sin constante, si todas las entradas son nulas la salida también lo es.
        a += u.T @ u
        b += u.T @ v
    return np.linalg.solve(a + 50 * np.eye(len(a)), b)


def estimate(x, coeff):
    return np.concatenate(
        [
            (features(x[i : i + 96]) @ coeff).astype("f").reshape(-1, 38, 39)
            for i in range(0, len(x), 96)
        ]
    )


def dependence(c, y, d):
    e = (c - y).reshape(len(c), 38, 13, 3)
    # Fracción de energía del error proyectada sobre el vector constante de 13 zonas.
    same = e.mean(2)
    redgreen = e[:, :, :, 1] - e[:, :, :, 0]

    def one(mask):
        def share(x):
            sub = x[mask].astype(float)
            return float(np.mean(sub.mean(1) ** 2) / max(1.0e-9, np.mean(sub**2)))

        return dict(
            windows=int(mask.sum()),
            common=share(e),
            greenMinusRed=share(redgreen),
            biasRGB=(same[mask].mean(0) * 16).tolist(),
        )

    return dict(
        boundary=one(abs(d - 0.10) <= 0.03),
        tail=one(np.broadcast_to(AXIS >= 9, d.shape)),
    )


def evaluate(x, y, d, t, old, beta):
    report = {}
    for label, c in [
        ("image", x[:, :, 133:172]),
        ("linear", estimate(x, beta)),
        ("net116", old),
        ("oracle", y),
    ]:
        clocks = identify(c, np.ones(len(c)))
        report[label] = dict(
            error=colorStats(c, y, d),
            dependence=dependence(c, y, d),
            clocks={k: clockMetrics(v, t) for k, v in clocks.items()},
        )
    return report


if __name__ == "__main__":
    beta = fit()
    write(ROOT / "r121/Coeficientes.json", beta.tolist())
    summary = evaluate(*history(FIT[6:]), beta)
    write(ROOT / "r121/Comparacion.json", summary)
    for label, m in summary.items():
        print(
            label,
            round(m["error"]["boundary"], 3),
            round(m["dependence"]["boundary"]["common"], 3),
            [
                (k, v["slow"]["hit"], v["spuriousCrossings"])
                for k, v in m["clocks"].items()
            ],
        )
