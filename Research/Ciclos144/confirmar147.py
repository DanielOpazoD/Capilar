"""Decisión óptica. Ninguna fecha propuesta ni proyección en esta interfaz."""

import numpy as np
from motores133 import calibrate, apply
from referencias144 import merge
from confirmar139 import evidence, confirm, sustained


def observe(z, o, h, ref, gate):
    f = evidence(h, ref)
    accept, margin = confirm(f, gate)
    d, u, w = merge(z, o)
    v = z["vote"].astype(float)
    s = z["stable"].astype(float)
    vote = (w * v).sum(1)
    support = (w * s).sum(1)
    twin = np.minimum(s[:, 0, -2:].mean(1), s[:, 1, -2:].mean(1))
    terminal = d[:, -3:].max(1)
    persisted = (
        sustained(f)
        & (terminal <= 0.10)
        & (vote[:, -3:].min(1) > 0)
        & (support[:, -1] > 0)
    )
    # Exigir evidencia independiente en ambas ramas externas o una de ellas
    # más el testigo que sólo ve tejido. La conjunta no cuenta dos veces.
    n = (s[:, :3, -2:].mean(2) > 0).sum(1)
    persisted &= n >= 2
    external = (v[:, :2, -1].mean(1) + s[:, :2, -1].mean(1)) * 0.5
    each = 0.5 * (v[:, :, -1] + s[:, :, -1])
    summary = np.column_stack(
        [
            v[:, :, -1],
            s[:, :, -1],
            v[:, :, -4:].mean(2),
            s[:, :, -4:].mean(2),
            z["level"][:, :, -3:].mean(2),
            z["sigma"][:, :, -3:].mean(2),
            each.std(1),
            external,
            each.min(1),
            twin,
            terminal,
            d[:, -6:-3].mean(1) - d[:, -3:].mean(1),
            u[:, -3:].mean(1),
            (d + u)[:, -3:].max(1),
            w[:, :, -3:].mean(2),
            np.abs(v[:, 0] - v[:, 1]).mean(1),
            np.abs(v[:, 2] - v[:, 3]).mean(1),
            np.abs(d - h["level"].mean(1)).mean(1),
        ]
    )
    # No usar el nombre de cámara, escenario, mano o duración del simulador.
    design = np.column_stack([f["inputs"], summary, o["signal"]])
    fused = 0.5 * (vote[:, -1] + support[:, -1])
    return dict(
        persistent=persisted,
        earlier=accept,
        score=fused,
        terminal=terminal,
        uncertainty=u[:, -3:].mean(1),
        design=design,
        margin142=margin,
        old=f["score"],
        raw=np.column_stack(
            [
                f["score"],
                f["prior"],
                margin,
                fused,
                external,
                each[:, 2],
                each[:, 3],
                twin,
                fused - 0.45 * each.std(1),
            ]
        ),
    )


def factors(obs, models):
    return np.column_stack([obs["raw"], *[apply(obs["design"], m) for m in models]])


def decide(obs, policy):
    z = factors(obs, policy["models"])
    value = (
        (z - np.array(policy["center"]))
        / np.array(policy["scale"])
        @ np.array(policy["weights"])
    )
    margin = value - policy["cut"]
    return obs["persistent"] & (margin > 0), margin


def balance(scores, controls, recovered, start, temperature):
    """Maximizar la separación frente a la cola de controles históricos.

    Los pesos no negativos suman uno. No se accede a los relojes. Una
    penalización mantiene el centro cerca de un consenso multirreferencia.
    """
    # Se limita la contribución de un solo detector mediante contracción.
    logw = np.log(0.6 * start + 0.4 / len(start))
    neg = scores[controls]
    pos = scores[recovered]
    for j in range(120):
        w = np.exp(logw - logw.max())
        w /= w.sum()
        v = neg @ w
        tail = np.exp((v - v.max()) / temperature)
        tail /= tail.sum()
        target = tail @ v
        focus = np.exp(-np.minimum(30, ((pos @ w - target) / 0.45) ** 2))
        focus /= max(focus.sum(), 1e-8)
        grad = focus @ pos - tail @ neg - 0.7 * (w - start)
        logw += 0.25 * grad / (1 + j / 30) ** 0.5
    return 0.8 * w + 0.2 * start


def learn(obs, data):
    from desarrollo139 import summary

    y = data["ok"]
    fit = data["batch"] < 18
    design = obs["design"]
    old = obs["old"]
    models = [calibrate(design, y, fit & m) for m in (old > -99, old > -2, old > 0)]
    raw = factors(obs, models)
    p = obs["persistent"]
    center = raw[fit & p].mean(0)
    scale = raw[fit & p].std(0).clip(0.1)
    scores = (raw - center) / scale

    def rule(**kw):
        w = np.zeros(scores.shape[1])
        for k, v in kw.items():
            w[int(k[1:])] = v
        return w / w.sum()

    # Pesos sobre evidencias estandarizadas. Las familias externas pueden
    # aportar sin que su acuerdo imponga independencia estadística.
    choices = dict(
        adaptive=rule(s0=1, s3=2, s9=1, s10=2),
        conservative=rule(s2=2, s3=1, s10=1),
        tissue=rule(s0=1, s2=1, s5=2, s10=1),
        separate=rule(s0=1, s4=1, s7=1, s10=1),
        optical=rule(s1=2, s3=1, s8=1, s10=1),
        calibrated=rule(s9=1, s10=2, s11=1),
        composite=rule(s2=1, s3=1, s4=1, s5=1, s6=1, s10=1),
        paired=rule(s0=2, s1=1, s3=1, s4=1, s5=1, s6=1),
        consensus=rule(s0=1, s3=1, s10=1),
        raw=rule(s0=1, s3=1),
        split=rule(s2=1, s3=1),
        auxiliary=rule(s1=2, s2=2, s3=1, s9=1),
    )
    for temp in (0.075, 0.20):
        choices[f"balance{temp}"] = balance(
            scores, fit & p & ~y, fit & p & y, choices["paired"], temp
        )
    tests = {}
    # En cada una de las cinco rondas recientes, dejar fuera sus tres
    # bancos al calcular el máximo de controles de las demás rondas.
    calibration = np.maximum(-1, (data["batch"] - 18) // 3)
    for name, w in choices.items():
        value = scores @ w
        neg = p & ~y
        retained = np.zeros(len(p), bool)
        guard = 0.10 * value[fit & p].std()
        for j in range(5):
            held = calibration == j
            retained |= held & p & (value > value[neg & ~held].max() + guard)
        cut = value[neg].max() + guard
        mask = p & (value > cut)
        tests[name] = dict(
            result=summary(data, mask),
            oof=summary(data, retained),
            cut=float(cut),
            guard=float(guard),
            weights=w.tolist(),
        )

    def utility(name):
        test = tests[name]
        r = test["result"]
        o = test["oof"]
        return (
            -o["recent"]["fp"],
            r["recentSlow"]["valid"]
            + 0.5 * o["recentSlow"]["valid"]
            + 0.15 * r["recent"]["valid"]
            + 0.03 * r["all"]["valid"],
        )

    winner = max(choices, key=utility)
    policy = dict(
        models=models,
        center=center.tolist(),
        scale=scale.tolist(),
        weights=tests[winner]["weights"],
        cut=tests[winner]["cut"],
    )
    mask, _ = decide(obs, policy)
    assert not (mask & ~y).any()
    return policy, dict(
        choice=winner,
        results=tests,
        prior=summary(data, obs["earlier"]),
        persistent=summary(data, p),
        controls=int((p & ~y).sum()),
    )
