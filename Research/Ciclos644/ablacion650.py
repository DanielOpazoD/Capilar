"""Ablación de las salidas continuas de 645. Desde Ciclos644 con entorno.sh

    "$P" -B ablacion650.py --autoprueba
    "$P" -B ablacion650.py                          # Ablacion650.csv, dos etapas
    "$P" -B ablacion650.py --etapa 649 --salida /ruta/prueba.csv

Cada fila reúne las dos réplicas de una etapa para una sola exposición del grupo
general. Se incluyen todas las familias, sin aplicar umbrales, máscaras de validez
ni recortes del reloj. No se simula la decisión de emitir una cifra.

* ordenPct compara llegada y mixta de la MISMA familia. Valor mayor favorece
  llegada. Cada empate exacto cuenta medio, también en ambas AUC.
* aucMixta y aucControles comparan la llegada con la mixta o los seis controles
  de OTRAS familias. Se excluye la pendiente a 8 s de ambas clases.
* maeBrutoS usa todas las llegadas. Es el mismo reloj para las dos cabezas de
  clasificación de una red y se repite para facilitar el filtrado del CSV.
* Los deltas restan la misma cabeza del control 0. El orden va en puntos
  porcentuales, las AUC en la escala 0–1 y el tiempo en segundos. Los intervalos
  normales del 95 % usan jackknife pareado por familia y son descriptivos.

La comparación control 0 contra red 1 estudia la supervisión adicional conjunta
con datos e inicialización comunes. El ensamble combina otras semillas y pesos.
Las comparaciones cruzadas entre familias no son ensayos independientes.
"""

import argparse
import csv
from pathlib import Path

import numpy as np

NETWORKS = {
    "control0": ("controlScore", "controlSingle", "controlTime"),
    "pareada1": ("pairedScore", "pairedSingle", "pairedTime"),
    "ensamble123": ("score", "pair", "t"),
}
LABELS = ("llega", "mixta", "detenida", "sombra", "reflejo", "extendida", "giro", "pendiente")
METRICS = ("ordenPct", "aucMixta", "aucControles", "maeBrutoS")
DELTAS = ("deltaOrdenPP", "deltaAucMixta", "deltaAucControles", "deltaMaeBrutoS")


def _average(values):
    """Media y estimaciones al retirar cada familia por separado."""
    total = values.sum()
    return total / len(values), (total - values) / (len(values) - 1)


def _credit(x, y):
    return (x > y).astype(float) + 0.5 * (x == y)


def _cross_auc(positive, negative):
    """AUC sin diagonal y jackknife exacto en O(n log n), sin matriz de pares."""
    n, k = negative.shape
    # Cada fila i compara su llegada con los k controles de cada otra familia.
    # Al omitir i se retiran tanto su fila como su columna, ambas sin diagonal.
    negatives = np.sort(negative.ravel())
    positives = np.sort(positive)
    row = (np.searchsorted(negatives, positive, "left")
           + np.searchsorted(negatives, positive, "right")) * 0.5
    column = (n - (np.searchsorted(positives, negative, "left")
                   + np.searchsorted(positives, negative, "right")) * 0.5).sum(axis=1)
    diagonal = _credit(positive[:, None], negative).sum(axis=1)
    row -= diagonal
    column -= diagonal
    total = row.sum()
    if total != column.sum():
        raise ValueError("Comparaciones cruzadas incoherentes")
    auc = total / (n * (n - 1) * k)
    leave = (total - row - column) / ((n - 1) * (n - 2) * k)
    return auc, leave


def _metrics(scores, errors):
    positive = scores[:, 0]
    mixed = scores[:, 1]
    return (
        _average(100 * _credit(positive, mixed)),
        _cross_auc(positive, scores[:, 1:2]),
        _cross_auc(positive, scores[:, 1:7]),
        _average(errors),
    )


def _series(rows, fields):
    """Alinear por identidad, nunca por el orden supuesto de llegada y mixta."""
    groups = {}
    for i, row in enumerate(rows):
        if row["origen"] != "general":
            continue
        family = groups.setdefault(row["grupo"], {})
        if row["caso"] in family:
            raise ValueError("Se repite un caso en la familia")
        family[row["caso"]] = i
    if len(groups) < 3 or any(set(g) != set(LABELS) for g in groups.values()):
        raise ValueError("Se requieren al menos tres familias generales completas")
    index = np.asarray([[g[k] for k in LABELS] for g in groups.values()])
    truth = np.asarray([rows[i]["verdad"] for i in index[:, 0]], dtype=float)
    if not ((truth > 0) & (truth <= 8)).all():
        raise ValueError("T90 de referencia inválido")
    values = {}
    for keys in NETWORKS.values():
        for k in keys:
            x = np.asarray(fields[k], float)
            if x.shape != (len(rows),) or not np.isfinite(x[index]).all():
                raise ValueError(f"Faltan salidas continuas en {k}")
            values[k] = x[index]
    return truth, values


def compare(rows, fields, stage, camera):
    truth, data = _series(rows, fields)
    n = len(truth)
    output = []
    baseline = {}
    for name, (logit, paired, clock) in NETWORKS.items():
        errors = abs(data[clock][:, 0] - truth)
        for head, key in (("llegada", logit), ("orden", paired)):
            scores = data[key]
            result = _metrics(scores, errors)
            ref = baseline.setdefault(head, result)
            record = {
                "etapa": stage, "camara": camera, "grupo": "general",
                "red": name, "cabeza": head, "familias": n, "senales": 8*n,
                "empatesPar": int(np.sum(scores[:, 0] == scores[:, 1])),
                "paresMixtaDistintas": n * (n - 1),
                "paresControlesDistintas": 6 * n * (n - 1),
            }
            record.update({k: float(item[0]) for k, item in zip(METRICS, result, strict=True)})
            for k, (score, leave), (base, leave_base) in zip(DELTAS, result, ref, strict=True):
                delta = score - base
                diff = leave - leave_base
                radius = 1.959963984540054 * np.sqrt((n - 1) * np.mean((diff - diff.mean())**2))
                record[k] = float(delta)
                record[k + "Inf95"] = float(delta - radius)
                record[k + "Sup95"] = float(delta + radius)
            output.append(record)
    return output


def collect(stages, cameras, work, read):
    output = []
    used = set()
    for stage, splits in stages.items():
        identities = None
        for camera in cameras:
            rows, blocks = [], []
            for split in splits:
                bank = split + camera
                subset = read(bank)
                with np.load(work / f"{bank}_645.npz", allow_pickle=False) as archive:
                    values = {k: archive[k] for keys in NETWORKS.values() for k in keys}
                if any(v.shape != (len(subset),) for v in values.values()):
                    raise ValueError("Observaciones desalineadas en " + bank)
                rows.extend(subset)
                blocks.append(values)
            current = [(r["id"], r["grupo"], r["caso"], r["origen"], r["verdad"]) for r in rows]
            if identities is None:
                ids = {r["grupo"] for r in rows}
                if used.intersection(ids):
                    raise ValueError("Solapamiento entre etapas")
                used.update(ids)
                identities = current
            elif identities != current:
                raise ValueError("Las cámaras deben observar las mismas familias")
            fields = {k: np.concatenate([part[k] for part in blocks]) for k in blocks[0]}
            output.extend(compare(rows, fields, stage, camera))
    return output


def self_test():
    """La implementación de referencia enumera todos los pares de cinco familias."""
    p = np.array([0, 2, 3, 3, 2], float)
    q = np.array([[1, 0, 0], [2, 2, 4], [4, 0, 1], [2, 1, 1], [2, 1, 3]], float)
    for negatives in (q, q[:, :1]):
        estimate, leave = _cross_auc(p, negatives)
        for removed, score in enumerate([estimate, *leave], start=-1):
            direct = [
                float(x > y) + 0.5 * float(x == y)
                for i, x in enumerate(p) for j, group in enumerate(negatives)
                if i != j and removed not in (i, j) for y in group
            ]
            np.testing.assert_allclose(score, np.mean(direct), rtol=0, atol=1e-14)
    rows = [
        {"caso": k, "origen": "general", "grupo": i, "verdad": 2 if k == "llega" else None}
        for i in range(5) for k in reversed(LABELS)
    ]
    positive = np.array([r["caso"] == "llega" for r in rows], float)
    features = {k: np.zeros(len(rows)) for keys in NETWORKS.values() for k in keys}
    features["pairedScore"] = positive
    features["pairedSingle"] = -positive
    features["pairedTime"] = 9.0 * positive
    out = compare(rows, features, 649, "prueba")
    np.testing.assert_equal([r["ordenPct"] for r in out], [50, 50, 100, 0, 50, 50])
    np.testing.assert_equal([r["aucMixta"] for r in out], [0.5, 0.5, 1, 0, 0.5, 0.5])
    np.testing.assert_equal(out[2]["deltaAucControlesInf95"], 0.5)
    np.testing.assert_equal(out[2]["deltaMaeBrutoS"], 5)
    np.testing.assert_equal(out[3]["deltaOrdenPP"], -50)
    np.testing.assert_equal(out[0]["empatesPar"], 5)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--autoprueba", action="store_true")
    cli.add_argument("--etapa", choices=("649", "650", "ambas"), default="ambas")
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()
    if args.autoprueba:
        self_test()
        print("Autoprueba con datos ficticios superada")
        return
    from banco644 import CAMERAS, CONFIRM, EXAM, WORK, rows

    stages = {"649": EXAM, "650": CONFIRM}
    if args.etapa != "ambas":
        stages = {args.etapa: stages[args.etapa]}
    records = collect(stages, CAMERAS, WORK, rows)
    target = args.salida or WORK / ("Ablacion650.csv" if len(stages) == 2 else f"Ablacion_{args.etapa}.csv")
    with target.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    print(target)


if __name__ == "__main__":
    main()
