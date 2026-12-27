"""Reconstrucción regularizada del cambio RGB medio bajo luz constante.

Los objetivos se usan exclusivamente en desarrollo. Se excluyen píxeles
recortados, se conserva la ausencia de evidencia y se registran por separado
cuatro sectores y cuatro referencias de iluminación.
"""

import numpy as np
from rutas246 import T, LAST, EARLIER, DEV, ROOT, BUILD, A, write
from atlas80 import GRID


def layout():
    x, y = GRID.T
    radius = np.hypot(x, y)
    masks = [
        (radius <= 1.02) & (u * x > 0.085) & (v * y > 0.085)
        for u in (-1, 1)
        for v in (-1, 1)
    ]
    groups = np.zeros((9, 150), "f")
    groups[:5, :127] = np.stack(masks + [radius <= 0.92])
    for j, (i, k) in enumerate([(127, 135), (135, 140), (140, 145), (145, 150)]):
        groups[5 + j, i:k] = 1
    return groups / groups.sum(1, keepdims=True)


GROUPS = layout()


def fields(raw):
    a = np.asarray(raw, dtype="f")
    if a.shape[1:] != (39, 150, 4) or not np.isfinite(a).all():
        raise ValueError("Se requieren reposo y 38 ventanas con 150 puntos registrados")
    rgb = a[..., :3]
    base = rgb[:, :1]
    now = rgb[:, 1:]
    good = (base > 2) & (base < 253) & (now > 2) & (now < 253)
    quality = a[..., 3].clip(0, 1)
    q = np.minimum(quality[:, 1:], quality[:, :1])

    def avg(x):
        return np.moveaxis(np.moveaxis(x, -1, -2) @ GROUPS.T, -1, -2)

    w = good * (0.15 + 0.85 * q[..., None])
    wsum = avg(w)
    diff = now - base
    val = avg(w * diff) / wsum.clip(0.001)
    rms = np.sqrt(np.maximum(0, avg(w * diff**2) / wsum.clip(0.001) - val**2))
    log = avg(w * np.log(now.clip(1) / base.clip(1))) / wsum.clip(0.001)
    support = (q > 0.01).astype("f") @ GROUPS.T
    valid = avg(good.astype("f"))
    quad = (support[:, :, :4] >= 0.20) & (valid[:, :, :4, 1] > 0.55)
    witness = val[:, :, 5:]
    ref = np.median(witness, 2)
    direct = val[:, :, 4]
    rel = direct - ref
    dev = val[:, :, :4] - ref[:, :, None]
    spread = dev.std(2)
    refsd = witness.std(2)
    uncertainty = np.hypot(spread[:, :, 1], refsd[:, :, 1])
    rest = base[:, :, :127].mean(2)
    maps = [
        direct,
        ref,
        rel,
        spread,
        refsd,
        log[:, :, 4],
        np.median(log[:, :, 5:], 2),
        rms[:, :, 4],
        wsum[:, :, 4],
        valid[:, :, 4],
        np.broadcast_to(rest, direct.shape),
        np.median(dev, 2),
        dev.min(2),
        dev.max(2),
    ]
    maps.extend([witness[:, :, j] for j in range(4)])
    # Interacciones sin tiempo absoluto. El recorte o la pérdida de soporte
    # pueden hacer que la diferencia bruta sea engañosa.
    maps.extend(
        [
            rel * (1 - valid[:, :, 4]),
            rel * wsum[:, :, 4],
            rel * rest / 255,
            rel * np.tanh(spread / 10),
            rel * np.tanh(refsd / 10),
            rel * np.tanh(abs(rel) / 8),
        ]
    )
    x = np.concatenate(maps, axis=2)
    green = dev[:, :, :, 1]
    aux = np.stack(
        [
            quad.sum(2),
            uncertainty,
            green.min(2),
            green.max(2),
            valid[:, :, 4, 1],
            direct[:, :, 1],
            rel[:, :, 1],
            refsd[:, :, 1],
            support[:, :, :4].min(2),
            np.all(valid[:, :, 5:, 1] > 0.5, axis=2),
        ],
        2,
    )
    return x, aux


def obs(raw):
    v = [fields(raw[i : i + 64]) for i in range(0, len(raw), 64)]
    return tuple(np.concatenate(a) for a in zip(*v))


def labels():
    collected = []
    for k in DEV:
        bank = {}
        for name in (str(k), "deriva", "estres"):
            with np.load(BUILD / f"ciclos{k - 5}/luz" / (name + ".npz")) as a:
                v = a["valid"]
                changes = (a["rgb"][v] - a["rest"][v, None]).mean(2)
                bank.update(zip(a["keys"][v], changes))
        with np.load(A / f"celdas{k}.npz") as f:
            assert len(bank) == len(f["keys"])
            collected.extend(bank[key] for key in f["keys"])
    y = np.stack(collected)
    assert np.isfinite(y).all()
    return y


def fit(x, y):
    z = x.reshape(-1, x.shape[2]).astype(float)
    center = z.mean(0)
    scale = z.std(0).clip(0.001)
    design = np.column_stack([np.ones(len(z)), ((z - center) / scale).clip(-4, 4)])
    v = y.reshape(-1, 3)
    weights = np.ones(len(z))
    for _ in range(4):
        matrix = design.T * weights
        coef = np.linalg.solve(
            matrix @ design + 400 * np.eye(design.shape[1]), matrix @ v
        )
        weights = 2 / np.linalg.norm(design @ coef - v, axis=1).clip(2)
    return dict(center=center.tolist(), scale=scale.tolist(), coef=coef.tolist())


def reconstruct(x, model):
    d = ((x - model["center"]) / model["scale"]).clip(-4, 4)
    c = np.asarray(model["coef"])
    return d @ c[1:] + c[0]


def run():
    x, aux = obs(np.load(LAST / "reticula/dev.npy", mmap_mode="r"))
    y = labels()
    d = np.load(EARLIER / "desarrollo.npz")
    groups = d["g"]
    pred = np.zeros(y.shape)
    for k in DEV:
        test = groups == k
        pred[test] = reconstruct(x[test], fit(x[~test], y[~test]))
    model = fit(x, y)
    write(ROOT / "Color247.json", model)
    np.savez(T / "color.npz", color=pred, aux=aux)
    slow = (d["t"] >= 6) & (d["t"] < 8)
    # Conservar errores medios por perfil y percentiles para auditar sin imágenes.
    diff = np.stack(
        [
            aux[:, :, 5] - y[:, :, 1],
            aux[:, :, 6] - y[:, :, 1],
            pred[:, :, 1] - y[:, :, 1],
        ],
        -1,
    )
    np.savez_compressed(
        ROOT / "ColorDesarrollo.npz",
        error=abs(diff).mean(1),
        end=abs(diff[:, -4:]).mean(1),
        slow=slow,
        groups=groups,
        rgb=abs(pred - y).mean(1),
        q=(aux[:, :, 0] == 4).mean(1),
    )
    print(
        "Error absoluto verde directo, referencia y estimado",
        abs(diff).mean((0, 1)),
        abs(diff[slow]).mean((0, 1)),
        flush=True,
    )


if __name__ == "__main__":
    run()
