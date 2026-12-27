"""Evaluación por toma y por mano. No seleccionar el mejor instante retrospectivamente."""

from bancos132 import CACHE, ROOT, load_np, folder, names, NEW, write, read
from cola132 import forecast
from evidencia108 import AXIS
import numpy as np

LEVELS = np.array([0.10, 0.05, 0.01, 0])
TAGS = ["90", "95", "99", "100"]


def outcome(k):
    tag = {"137": "", "deriva137": "Deriva", "estres137": "Estres"}[k]
    rr = [
        r for r in read(ROOT / "r137" / f"Lecturas{tag}.json") if r["idx"] is not None
    ]
    v = load_np(folder(k) / "134.npz")
    assert len(rr) == len(v["q"]) and all(r["idx"] == i for i, r in enumerate(rr))
    t = np.array([r["T"] or -1 for r in rr])
    hand = np.array([r["seed"] for r in rr])
    delta = np.array([r["onset"] - r["start"] for r in rr])
    traj = load_np(CACHE / "trayectorias" / f"{names[k]}.npz")
    by_key = {key: i for i, key in enumerate(traj["keys"])}
    keys = np.array([by_key[r["key"]] for r in rr])
    blanch = traj["hasBlanching"][keys].astype(bool)
    truth = traj["deficit"][keys]
    times = traj["seconds"]
    assert times.shape == (301,) and np.allclose(times, np.arange(301) / 30)
    assert np.allclose(traj["t90"][keys][t > 0], t[t > 0], atol=1e-5)
    x = AXIS[None, :] + delta[:, None]
    d = np.stack([np.interp(ti, times, curve) for ti, curve in zip(x, truth)])
    q, prob = v["q"], v["prob"]
    # La exposición termina 125 ms después del centro.
    obs = q[:, :, 0, 1]

    results = {}
    for j, step in enumerate([2, 4, 8], 1):
        end = 38 - step
        mid = x[:, :end]
        dest = x[:, step:]
        gt = d[:, step:]
        med = q[:, :end, j, 1]
        current = obs[:, :end]
        log = forecast(obs, step)[:, :end]
        low = q[:, :end, j, 0]
        high = q[:, :end, j, 2]
        scores = prob[:, :end, j, :]
        known = (
            (mid >= 0) & (dest <= 10) & (np.arange(end)[None, :] >= 4) & blanch[:, None]
        )
        before = (mid + 0.125 < t[:, None]) & (t[:, None] > 0)
        after = (mid + 0.125 >= t[:, None]) & (t[:, None] > 0)
        tail = (gt <= 0.10) & (gt >= 0) & (dest >= t[:, None]) & (t[:, None] > 0)
        slow = (t[:, None] >= 6) & (t[:, None] < 8)

        def summary(mask):
            mask = known & mask
            n = mask.sum(1)
            selected = n > 0
            indices = np.flatnonzero(selected)
            h, inverse = np.unique(hand[selected], return_inverse=True)
            if not len(indices):
                return dict(hands=0, clips=0, windows=0)

            def reduce(v):
                each = np.where(mask, v, 0).sum(1)[selected] / n[selected]
                return np.bincount(inverse, weights=each) / np.bincount(inverse)

            def avg(v):
                return float(np.mean(reduce(v)))

            a, b, c = [reduce(abs(z - gt)) for z in (med, current, log)]
            rng = np.random.default_rng(134)
            draws = rng.integers(0, len(h), size=(2000, len(h)))

            def ci(deltas):
                return np.percentile(deltas[draws].mean(1), [2.5, 97.5]).tolist()

            thresholds = {}
            for m, name in enumerate(TAGS):
                yes = gt <= LEVELS[m]
                p = scores[:, :, m]
                # Estado al destino. Alcanzar fugazmente y retroceder no es persistencia.
                thresholds[name] = dict(
                    rate=avg(yes),
                    predicted=avg(p),
                    brier=avg((p - yes) ** 2),
                    persistence=avg((prob[:, :end, 0, m] - yes) ** 2),
                    logHard=avg((log <= LEVELS[m]) != yes),
                )
            return dict(
                hands=len(h),
                clips=len(indices),
                windows=int(n.sum()),
                mae=float(a.mean()),
                persistence=float(b.mean()),
                logarithmic=float(c.mean()),
                vsPersistence=ci(a - b),
                vsLog=ci(a - c),
                bias=avg(med - gt),
                covered=avg((gt >= low) & (gt <= high)),
                width=avg(high - low),
                thresholds=thresholds,
            )

        # Instantes fijos y todas las ventanas. La distinción por verdad sólo es para el análisis.
        fixed = np.arange(end)[None, :] == 21
        control = t[:, None] < 0
        sections = {
            "all": known,
            "beforeIntoTail": before & tail,
            "slowBeforeIntoTail": before & tail & slow,
            "afterIntoTail": after & tail,
            "slowAfterIntoTail": after & tail & slow,
            "beforeStillActive": before & (gt > 0.10),
            "overshoot": (t[:, None] > 0) & (gt < 0),
            "control": control,
            "fixedSlow": slow & fixed,
            "fixedControl": control & fixed,
            "fixedAll": fixed,
        }
        results[str(step / 4)] = {key: summary(ix) for key, ix in sections.items()}
    available = (x >= 0) & (x <= 10)
    byLevel = {}
    for label, cut in zip(TAGS, LEVELS):
        crossed = (d <= cut) & available
        byLevel[label] = int((crossed.any(1) & (t >= 6) & (t < 8)).sum())
    duration = {}
    full = traj["t90"]
    for group, mask in [
        ("all", np.isfinite(full)),
        ("slow", (full >= 6) & (full < 8)),
        ("limit", (full >= 8) & (full <= 10)),
    ]:
        values = {}
        for level in TAGS:
            first = traj["firstFrame" + level][mask]
            observed = np.isfinite(first)
            lag = first[observed] - full[mask][observed]
            values[level] = dict(
                total=len(first),
                reached=len(lag),
                notSeen=int((~observed).sum()),
                medianLag=float(np.median(lag)) if len(lag) else None,
            )
        duration[group] = values
    return dict(
        duration=duration,
        profiles=len(rr),
        withBlanching=int(blanch.sum()),
        slow=int(((t >= 6) & (t < 8)).sum()),
        seen=byLevel,
        results=results,
    )


if __name__ == "__main__":
    report = {names[k]: outcome(k) for k in NEW}
    write(ROOT / "r137/Pronostico.json", report)
