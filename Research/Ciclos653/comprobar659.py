"""Comprobación individual en CPU de cada lectura y una muestra de abstenciones.

Cargar entorno.sh y ejecutar este archivo con 658 o 659. La opción --revisar
comprueba además que las matrices de referencia de la caché sigan intactas.
"""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from banco653 import CAMERAS, CONFIRM, EXAM, WORK, blocks
from evaluar658 import evaluate, rank, save


def selection(batch):
    """Muestra fija de 650 con un segundo índice rotativo entre las ocho escenas."""
    mask = np.isfinite(batch).any(axis=1)
    offsets = np.arange(0, len(mask), 64)
    rotated = offsets + np.arange(len(offsets)) % 8
    mask[offsets] = True
    mask[rotated[rotated < len(mask)]] = True
    return mask


def _source(bank, names):
    from ensayo658 import read_signals

    rows, predictions = read_signals(bank)
    batch = np.column_stack([predictions[name] for name in names])
    if batch.shape != (len(rows), len(names)) or np.isinf(batch).any():
        raise ValueError("Salida de referencia incompleta")
    return rows, batch


def repeat(args):
    from banco644 import _threads

    from ensayo658 import read_individual

    bank, names, cycle = args
    _threads()
    _, batch = _source(bank, names)
    mask = selection(batch)
    cpu = np.full(batch.shape, np.nan)
    offset = 0
    for block in blocks(bank):
        end = offset + len(block[0])
        for j in np.flatnonzero(mask[offset:end]):
            out = read_individual(*(v[j] for v in block), stage=cycle)
            cpu[offset + j] = [out[name] for name in names]
        offset = end
    if offset != len(batch):
        raise ValueError(f"Faltan señales en {bank}")
    target = WORK / f"{bank}_cpu.npz"
    tmp = target.with_suffix(".tmp.npz")
    np.savez(tmp, names=names, batch=batch, cpu=cpu, mask=mask)
    tmp.replace(target)
    print(bank, int(mask.sum()), "observaciones comprobadas", flush=True)


def compare(rows, names, old, new, mask):
    if old.shape != (len(rows), len(names)) or old.shape != new.shape:
        raise ValueError("Lectores o filas incompatibles")
    np.testing.assert_array_equal(mask, selection(old))
    if mask.dtype != bool or np.isinf(new).any() or np.isfinite(new[~mask]).any():
        raise ValueError("Respuesta CPU inválida o sin comprobar")
    target = np.array([row["verdad"] or np.nan for row in rows])
    n = int(mask.sum())
    admitted = int(np.isfinite(old).any(1).sum())
    report = {
        "n": n,
        "conCifra": admitted,
        "abstencionesMuestreadas": n - admitted,
        "lectores": {},
    }
    for name, a, b in zip(names, old.T, new.T, strict=True):
        delta = abs(a - b)
        delta = delta[np.isfinite(delta)]
        changed = np.isfinite(a) != np.isfinite(b)
        flips = (abs(a - target) < 0.5) != (abs(b - target) < 0.5)
        report["lectores"][name] = {
            "cambiosAdmision": int(changed.sum()),
            "cambiosAcierto": int(flips.sum()),
            "difMax": float(delta.max()) if delta.size else None,
            "alertasNumericas": int((delta > 0.0002).sum()),
            "maeDesviacion": float(delta.mean()) if delta.size else None,
        }
    return report


def review(bank, names):
    rows, old = _source(bank, names)
    with np.load(WORK / f"{bank}_cpu.npz", allow_pickle=False) as data:
        if tuple(data["names"]) != tuple(names):
            raise ValueError("Los lectores de la comprobación cambiaron")
        np.testing.assert_array_equal(old, data["batch"])
        new, mask = data["cpu"], data["mask"]
    summary = compare(rows, names, old, new, mask)
    return (rows, dict(zip(names, new.T, strict=True))), summary


def run(cycle, reuse=False):
    from ensayo658 import apply_swift_veto

    replicas = {658: EXAM, 659: CONFIRM}[cycle]
    original = json.loads((WORK / f"Decision{cycle}.json").read_bytes())
    names = tuple(original["balance"])
    if not reuse:
        jobs = [(rep + c, names, cycle) for rep in replicas for c in CAMERAS]
        workers = min(len(jobs), int(os.environ.get("CAPILAR_PROCESOS", "6")))
        with ProcessPoolExecutor(workers) as pool:
            list(pool.map(repeat, jobs))
    cases, summaries = {}, {}
    for rep in replicas:
        cases[rep] = {}
        for c in CAMERAS:
            cases[rep][c], summaries[rep + c] = review(rep + c, names)
    second = evaluate(cases)
    if cycle == 658:
        apply_swift_veto(
            second, json.loads((WORK / "MetricasSwift658.json").read_bytes())
        )
    decision = second["decision"]
    same = (
        decision["lector"] == original["lector"]
        and decision["elegibles"] == original["elegibles"]
    )
    report = {
        "igualSeleccionYVetos": same,
        "igualOrden": rank(decision) == rank(original),
        "igualesMotivos": decision["vetos"] == original["vetos"],
        "series": summaries,
        "decisionCPU": decision,
    }
    dest = WORK / "individual"
    dest.mkdir(exist_ok=True)
    save(cases, second, dest, cycle=cycle)
    (WORK / f"Comprobacion{cycle}.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    if not same:
        raise ValueError("La relectura modifica la selección o los vetos")
    print("Relectura", cycle, decision["lector"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ciclo", type=int, choices=(658, 659))
    cli.add_argument("--revisar", action="store_true")
    args = cli.parse_args()
    run(args.ciclo, args.revisar)
