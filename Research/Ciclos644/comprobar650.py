"""Releer las cifras una a una en CPU y repetir la selección con sus tiempos."""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch

from banco644 import CAMERAS, CONFIRM, EXAM, WORK, blocks
from ensayo649 import (
    apply_swift_veto,
    read_individual,
    read_signals,
    stage_for,
    swift_metrics,
)
from evaluar649 import evaluate, save


def selection(batch):
    # El muestreo fijo por sí solo visita solo la primera de las ocho
    # variantes. Se incluye además una posición rotativa por cada bloque.
    mask = np.isfinite(batch).any(1)
    mask[::64] = True
    order = np.arange(len(mask) // 64)
    mask[64 * order + order % 8] = True
    return mask


def repeat(arg):
    bank, names = arg
    dest = WORK / f"{bank}_cpu.npz"
    stage = stage_for(bank)
    obs, pred = read_signals(bank)
    batch = np.column_stack([pred[k] for k in names])
    use = selection(batch)
    new = batch.copy()
    start = 0
    torch.set_num_threads(1)
    for args in blocks(bank):
        end = start + len(args[0])
        for j in np.flatnonzero(use[start:end]):
            # Algunos módulos históricos cambian el número de hilos al importarse.
            if torch.get_num_threads() != 1:
                torch.set_num_threads(1)
            values = read_individual(*(v[j] for v in args), stage=stage)
            new[start + j] = [values[k] for k in names]
        start = end
    if start != len(obs):
        raise ValueError(f"Faltan filas en {bank}")
    np.savez(dest, names=names, batch=batch, cpu=new, mask=use)
    print(bank, int(use.sum()), "observaciones comprobadas", flush=True)


def review(bank, names):
    obs, pred = read_signals(bank)
    with np.load(WORK / f"{bank}_cpu.npz", allow_pickle=False) as arr:
        old, new, use = (arr[k] for k in ("batch", "cpu", "mask"))
        if tuple(arr["names"]) != tuple(names):
            raise ValueError("Se verificaron otros candidatos")
        np.testing.assert_array_equal(old, np.column_stack([pred[k] for k in names]))
    np.testing.assert_array_equal(selection(old), use)
    if np.isfinite(new[~use]).any() or np.isfinite(old[~use]).any():
        raise ValueError("Cifra sin verificar")
    truth = np.array([r["verdad"] or np.nan for r in obs])[:, None]
    result = {
        "n": int(use.sum()),
        "conCifra": int(np.isfinite(old).any(1).sum()),
        "lectores": {},
    }
    for i, k in enumerate(names):
        err = abs(new[:, i] - old[:, i])
        changed = np.isfinite(new[:, i]) != np.isfinite(old[:, i])
        flip = (abs(new[:, i] - truth[:, 0]) < 0.5) != (
            abs(old[:, i] - truth[:, 0]) < 0.5
        )
        result["lectores"][k] = {
            "cambiosAdmision": int(changed.sum()),
            "cambiosAcierto": int(flip.sum()),
            "difMax": float(np.nanmax(err)) if np.isfinite(err).any() else None,
            "alertasNumericas": int((err > 0.0002).sum()),
            "maeDesviacion": float(np.nanmean(err)) if np.isfinite(err).any() else None,
        }
    return (obs, dict(zip(names, new.T, strict=True))), result


def run(cycle, reuse=False):
    series = EXAM if cycle == 649 else CONFIRM
    if cycle in (651, 652):
        import banco651

        series = banco651.EXAM if cycle == 651 else banco651.CONFIRM
    original = json.loads((WORK / f"Decision{cycle}.json").read_bytes())
    names = tuple(original["balance"])
    if not reuse:
        jobs = [(p + c, names) for p in series for c in CAMERAS]
        with ProcessPoolExecutor(int(os.environ.get("CAPILAR_PROCESOS", "3"))) as pool:
            list(pool.map(repeat, jobs))
    cases, stats = {}, {}
    for p in series:
        cases[p] = {}
        for c in CAMERAS:
            cases[p][c], stats[p + c] = review(p + c, names)
    second = evaluate(cases)
    if cycle in (649, 651):
        apply_swift_veto(second, json.loads(swift_metrics(cycle).read_bytes()))
    if cycle == 651:
        from validar651 import veto

        veto(second)
    decision = second["decision"]
    same = (
        decision["lector"] == original["lector"]
        and decision["elegibles"] == original["elegibles"]
    )
    out = {"igualSeleccionYVetos": same, "series": stats, "decisionCPU": decision}
    dest = WORK / "individual"
    dest.mkdir(exist_ok=True)
    save(cases, second, dest, cycle=cycle)
    (WORK / f"Comprobacion{cycle}.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    if not same:
        raise ValueError(
            "La relectura modifica la decisión. Revisar antes de promover."
        )
    print("Relectura", cycle, decision["lector"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("ciclo", type=int, choices=[649, 650, 651, 652])
    cli.add_argument("--revisar", action="store_true")
    args = cli.parse_args()
    run(args.ciclo, args.revisar)
