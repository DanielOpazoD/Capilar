"""Auditoría pareada fuera del lector. El RGB sin pérdida solo puntúa la reconstrucción."""

import json
from collections import defaultdict

import numpy as np
import torch
from datos512 import feature

from rutas520 import HERE
from train517 import spatial

METHODS = ("observed", "arm2", "arm3", "ensemble")


def pair_indices(rows):
    """Orden libre entre filas. Cada trayectoria debe tener sus tres codificaciones."""
    groups = defaultdict(dict)
    for i, r in enumerate(rows):
        group = groups[r["tag"], r["seed"], r["case"]]
        crf = r["crf"]
        if crf in group:
            raise ValueError("CRF duplicado en trayectoria")
        group[crf] = i
    for group in groups.values():
        if set(group) != {0, 18, 28}:
            raise ValueError("Faltan codificaciones pareadas")
        for crf in (18, 28):
            yield group[0], group[crf]


@torch.inference_mode()
def predict(x, load):
    """Promediar las cuatro predicciones por brazo y luego ambos brazos, antes del MAE."""
    arms = []
    for arm in (2, 3):
        estimates = []
        for j in range(4 * arm, 4 * arm + 4):
            model = load(j).eval()
            if model.arm != arm:
                raise ValueError("Brazo de restauración incorrecto")
            estimates.append(model(x, details=True)[2])
        arms.append(torch.stack(estimates).mean(0))
    return [*arms, (arms[0] + arms[1]) * 0.5]


@torch.inference_mode()
def evaluate(rows, raw, load):
    """Los modelos solo reciben codificaciones con pérdida. Máscara común de spatial."""
    if len(rows) != len(raw):
        raise ValueError("Desajuste de señales y metadatos")
    pairs = list(pair_indices(rows))
    cases = []
    for start in range(0, len(pairs), 48):
        batch = pairs[start : start + 48]
        ref, src = zip(*batch, strict=True)
        x = torch.from_numpy(feature(raw[list(src)]))
        y = torch.from_numpy(feature(raw[list(ref)]))
        target, ok = spatial(y)
        obs, valid = spatial(x)
        mask = (valid & ok).squeeze(-1)
        z = torch.stack([obs, *predict(x, load)], dim=-1)
        # spatial produce 50 × log-contraste, recortado ±8. Se informa en unidades log.
        err = (z - target.unsqueeze(-1)).abs().double().mean(-2) / 50
        for i, (a, b) in enumerate(batch):
            r, s = rows[a], rows[b]
            good = bool(
                r["valid"]
                and s["valid"]
                and r["origin"] is not None
                and s["origin"] is not None
            )
            same = good and abs(r["origin"] - s["origin"]) <= 1e-6
            record = {
                "seed": s["seed"],
                "crf": s["crf"],
                "valid": good,
                "sameOrigin": same,
            }
            for label, k in (("all", 0), ("tail", 15)):
                m = mask[i, k:] & good
                count = int(m.sum())
                mae = err[i, k:][m].mean(0).tolist() if count else None
                record[label] = {"n": count, "mae": mae}
            cases.append(record)
    return cases


def summary(rows, phase="all"):
    pairs = [r for r in rows if r[phase]["n"]]
    hand = np.array([r["seed"] for r in pairs])
    n = np.array([r[phase]["n"] for r in pairs])
    out = {
        "candidatePairs": len(rows),
        "invalid": sum(not r["valid"] for r in rows),
        "pairs": len(pairs),
        "hands": len(set(hand)),
        "cellTimes": int(n.sum()),
    }
    if not pairs:
        return out
    mae = np.array([r[phase]["mae"] for r in pairs])
    out["maeByPair"] = dict(zip(METHODS, mae.mean(0).tolist(), strict=True))
    out["maeByCellTime"] = dict(
        zip(METHODS, np.average(mae, weights=n, axis=0).tolist(), strict=True)
    )
    diff = mae[:, 3] - mae[:, 0]
    hands = np.array([diff[hand == s].mean() for s in np.unique(hand)])
    out["ensembleMinusObservedByHand"] = float(hands.mean())
    out["handsImproved"] = int((hands < 0).sum())
    if len(hands) >= 2:
        resampled = (
            np.random.default_rng(519).choice(hands, (10000, len(hands))).mean(1)
        )
        out["bootstrap95ByHand"] = np.quantile(resampled, [0.025, 0.975]).tolist()
    return out


def report(cases):
    out = {
        "units": "MAE de log-contraste frente a CRF0 tras spatial (recorte de entrada ±0,16).",
        "support": "Mismo tiempo relativo y celda de la malla con referencia válida en ambas codificaciones.",
        "sameOrigin": "Instantes de retirada estimados a menos de 1 μs de diferencia o iguales.",
        "tail": "Muestras nominales a 8, 8,5, 9 y 9,5 segundos.",
        "interpretation": "La posición de la malla puede variar entre codificaciones. La referencia es la toma sin pérdida. Esta prueba no valida el color físico ni el T90.",
    }
    for label, c in (("both", None), ("crf18", 18), ("crf28", 28)):
        sub = [r for r in cases if c is None or r["crf"] == c]
        same = [r for r in sub if r["sameOrigin"]]
        out[label] = {
            "all": summary(sub),
            "sameOrigin": summary(same),
            "tail": summary(sub, "tail"),
            "tailSameOrigin": summary(same, "tail"),
        }
    return out


def main():
    from inferir517 import load
    from lector520 import verify

    verify(True)
    torch.set_num_threads(1)
    rows = list(
        map(json.loads, (HERE / "Evaluacion520.jsonl").read_text().splitlines())
    )
    cases = []
    with np.load(HERE / "Entradas520.npz", allow_pickle=False) as z:
        if set(z.files) != {r["tag"] for r in rows} or not rows:
            raise ValueError("Series de examen incompatibles")
        for tag in sorted(z.files):
            cases.extend(evaluate([r for r in rows if r["tag"] == tag], z[tag], load))
    result = report(cases)
    (HERE / "Restauracion519.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(result["both"]["all"])


if __name__ == "__main__":
    main()
