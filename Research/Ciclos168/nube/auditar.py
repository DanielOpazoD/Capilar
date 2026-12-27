"""Contrastar fichas, pesos y dos estimaciones de cómputo con Python estándar."""

import hashlib
import json
import re
from math import isclose, isfinite
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def check_stop(card):
    # El corte ocurre tras una validación, o tras comprobar el tiempo cada 20 pasos.
    i = card["index"]
    logs = card["history"]
    steps = card["steps"]
    check(100 <= steps <= 4500 and steps % 20 == 0, f"{i} intervalo de salida")
    check(all(x["seconds"] <= 220 for x in logs[:-1]), f"{i} siguió tras el límite")
    if steps < 4500:
        # El tiempo monotónico se registra justo antes de evaluar el límite.
        duration = card["end"] - card["begin"]
        check(
            duration >= 219.9 and logs[-1]["seconds"] >= 219.9,
            f"{i} salida antes del límite de tiempo",
        )


def one(root, k, hashes):
    folder = root / f"r{k}"
    report = read(folder / "Nube.json")
    bank = read(folder / "Banco.json")
    expected = {
        "program": sha(folder / f"entrenar{k}.py"),
        "model": sha(folder / f"red{k}.py"),
        "input": bank["sha"],
    }
    check(
        bank["shape"] == [38, 244] and bank["labels"] == 1526, "Dimensiones del banco"
    )
    check(
        bank["entrena"]["profiles"] == 6968 and bank["verifica"]["profiles"] == 480, k
    )
    check(set(bank["entrena"]["sets"]).isdisjoint(bank["verifica"]["sets"]), k)
    check(report["verified"] and report["cycle"] == k, folder)
    check(expected == hashes == report["sources"], f"{k} archivos")
    cards = read(folder / "Entrenamiento.json")
    check(len(cards) == report["networks"] == 12, f"{k} redes")
    check(sum(x["steps"] for x in cards) == report["steps"], f"{k} pasos")
    check(sum(x["examples"] for x in cards) == report["presentations"], f"{k} entradas")
    check(len({x["sha256"] for x in cards}) == len(cards), "Pesos duplicados")
    check(report["gpu"] == {"NVIDIA L4": 6}, "Asignación de GPU")
    check(
        re.fullmatch(r"sha256:[0-9a-f]{64}", report["sharedImageDigest"]),
        "Identificador de imagen",
    )
    intervals = {}
    for i, card in enumerate(cards):
        group, worker = divmod(i % 6, 3)
        check((card["group"], card["worker"], card["index"]) == (group, worker, i), i)
        check(card["train"] == bank["entrena"]["profiles"], i)
        check(card["validation"] == bank["verifica"]["profiles"], i)
        check(card["gpu"] == "NVIDIA L4", i)
        check(card["parameters"] == 221730, f"{i} número de parámetros")
        check(card["steps"] * card["batch"] == card["examples"], i)
        check(card["channels"] == 244 and card["family"] == i // 3, i)
        check(card["batch"] == 96 and 0 < card["selected"] <= card["steps"] <= 4500, i)
        logs = card["history"]
        expected_steps = {1, *range(100, card["steps"] + 1, 100), card["steps"]}
        check(
            [entry["step"] for entry in logs] == sorted(expected_steps),
            f"{i} controles de validación",
        )
        check_stop(card)
        check(logs[0]["seconds"] > 0 and logs[-1]["seconds"] <= card["seconds"], i)
        check(
            all(
                a["step"] < b["step"] and a["seconds"] <= b["seconds"]
                for a, b in zip(logs, logs[1:])
            ),
            i,
        )
        check(
            all(
                isfinite(item["loss"]) and isfinite(item["verification"])
                for item in logs
            ),
            i,
        )
        check(
            min(logs, key=lambda item: item["verification"])["step"]
            == card["selected"],
            f"Selección de pesos {i}",
        )
        check(card["begin"] < card["end"], i)
        intervals.setdefault((group, worker), []).append((card["begin"], card["end"]))
        check(all(card[name] == digest for name, digest in hashes.items()), i)
        check(sha(folder / "pesos" / f"color{i}.npz") == card["sha256"], i)
    # El contador de la tarea empieza antes de cargar datos y sigue para la segunda red.
    for i in range(6):
        first, last = cards[i], cards[i + 6]
        check(first["seconds"] < last["seconds"] <= 900, f"{i} duración de la tarea")
        check(
            all(
                card["history"][-1]["seconds"] <= card["end"] - card["begin"] + 0.1
                for card in (first, last)
            ),
            f"{i} duración del entrenamiento y del historial",
        )
    # Las dos redes de una tarea se ejecutan consecutivamente.
    spans = []
    for (begin, middle), (resume, end) in intervals.values():
        check(middle <= resume, f"{k} solapamiento de dos redes de una tarea")
        spans.append((begin, end))
    peak = max(sum(a <= t < b for a, b in spans) for t, _ in spans)
    check(peak == report["peak"], f"{k} simultaneidad")
    clock = sorted({t for span in spans for t in span})
    overlap = sum(
        b - a
        for a, b in zip(clock, clock[1:])
        if sum(left <= a and b <= right for left, right in spans) == peak
    )
    check(isclose(overlap, report["overlapSeconds"]), f"{k} duración del solapamiento")
    stages = report["stages"]
    check(
        {s["region"] for s in stages} == {"us-east4", "us-central1"}
        and len(stages) == 2,
        k,
    )
    check({s["phase"] for s in stages} == {0, 1}, "Fase regional")
    for s in stages:
        check(s["round"] == 1, "Una ejecución por región")
        check(s["region"] == ("us-east4", "us-central1")[s["phase"]], "Región")
        check(0 < s["seconds"] and s["client"] > 0, f"{k} duración de tarea")
        check(
            len(s["workerTrainingSeconds"]) == len(s["workerStartsFromRequest"]) == 3,
            "Tareas por región",
        )
        requests = []
        for worker in range(3):
            times = intervals[s["phase"], worker]
            training = round(sum(end - start for start, end in times), 3)
            check(training == s["workerTrainingSeconds"][worker], f"{k} tiempos GPU")
            delay = s["workerStartsFromRequest"][worker]
            check(-1 < delay < s["client"], f"{k} inicio de tarea")
            requests.append(times[0][0] - delay)
        # Los tres retardos se redondean al milisegundo respecto de la misma orden.
        check(max(requests) - min(requests) <= 0.00101, f"{k} orden de ejecución")
        check((s["gpu"], s["jobs"], s["mem"], s["cpu"]) == ("nvidia-l4", 3, 16, 4), k)
    check(0 < report["build"] <= 1200, f"{k} duración de compilación")
    for metric, usd in [("seconds", "usdByRun"), ("client", "usdWithWait")]:
        rate = 0.0001867 + 4 * 0.000018 + 16 * 0.000002
        estimate = (
            rate * sum(s[metric] * s["jobs"] for s in stages)
            + report["build"] * 0.006 / 60
        )
        check(isclose(estimate, report[usd]), f"{k} {usd}")
    return report


def verify_cpu_report(report, sources, cards):
    check(report["sources"] == sources, "CPU y GPU usaron fuentes distintas")
    check(report["profiles"] == 480, "Perfiles de la comprobación en CPU")
    check(report["absoluteTolerance"] == report["relativeTolerance"] == 1e-4, "Margen")
    rows = report["rows"]
    check(len(rows) == len(cards) == 12, "Pesos comprobados en CPU")
    for i, (card, row) in enumerate(zip(cards, rows)):
        selected = min(card["history"], key=lambda x: x["verification"])
        check(row["index"] == card["index"] == i, f"{i} orden de fichas")
        check(row["sha256"] == card["sha256"], f"{i} pesos")
        check(row["step"] == selected["step"], f"{i} paso verificado")
        check(row["gpu"] == selected["verification"], f"{i} referencia de GPU")
        delta = abs(row["cpu"] - row["gpu"])
        check(isfinite(delta) and row["delta"] == delta, f"{i} diferencia")
        check(row["ok"] and delta <= 1e-4 + 1e-4 * abs(row["gpu"]), f"{i} tolerancia")
        for key, n in (("probe", 480), ("precise", 74)):
            test = row[key]
            check((test["profiles"], test["cuts"]) == (n, 37), f"{i} cortes")
            check(0 <= test["retrospectiveChanged"] <= n, f"{i} cambios")
            for measure in ("forwardMaximum", "retrospectiveMaximum"):
                check(isfinite(test[measure]) and test[measure] >= 0, f"{i} diferencia")
        check(row["precise"]["forwardMaximum"] <= 1e-9, f"{i} dependencia futura")
    check(report["maximumDelta"] == max(r["delta"] for r in rows), "Diferencia máxima")
    check(report["verified"], "Comprobación CPU")
    for key in ("probe", "precise"):
        peak = max(row[key]["forwardMaximum"] for row in rows)
        changed = sum(row[key]["retrospectiveChanged"] for row in rows)
        total = sum(row[key]["profiles"] for row in rows)
        dtype = "float32" if key == "probe" else "float64"
        print(
            f"{dtype} · Máx. diferencia hacia adelante {peak:.7g}, "
            f"cambios retrospectivos en {changed}/{total} comparaciones."
        )
    print(f"Reproducción en CPU de 12 pérdidas, diferencia máxima {report['maximumDelta']:.7g}.")


def audit(root=ROOT):
    hashes = read(root / "nube" / "huellas.json")
    total = read(root / "Nube.json")
    reports = [one(root, k, hashes[str(k)]) for k in (170,)]
    check(len({r["sources"]["input"] for r in reports}) == 1, "Bancos distintos")
    check(
        reports[0]["build"] > 0 and all(r["build"] == 0 for r in reports[1:]),
        "Compilaciones",
    )
    running = 0
    for report in reports:
        running += report["usdWithWait"]
        check(isclose(report["cumulativeWithWait"], running), "Acumulado de la serie")
    matrices = read(root / "nube" / "matrices.json")
    check(matrices["input"] == hashes["170"]["input"], "Banco del inventario")
    bank = read(root / "r170" / "Banco.json")
    check(bank["parent"] == matrices["parent"], "Origen de las matrices")
    check(bank["pairs"] == 564 and bank["pairShape"] == [564, 38, 66], "Pares")
    check(
        set(matrices["hashes"]) == {"entrena_x", "entrena_label", "verifica_x",
                                   "verifica_label", "directo", "comprimido"}
        and all(re.fullmatch("[0-9a-f]{64}", h) for h in matrices["hashes"].values()),
        "Inventario de matrices",
    )
    previous = root.parent / "Ciclos162" / "Nube.json"
    if previous.is_file():
        prior_matrices = read(previous.parent / "nube" / "matrices.json")
        check(matrices == prior_matrices, "Las matrices cambiaron respecto al ciclo 164")
        prev_bank = read(previous.parent / "r164" / "Banco.json")
        check(prev_bank["sha"] == matrices["input"], "Banco diferente al de 164")
        check(matrices["parent"] == prev_bank["parent"], "Banco de origen incorrecto")
        check(matrices["input"] != matrices["parent"], "Falta el banco ampliado")
        estimate = read(previous)["usdWithWaitFrom77"] + running
        check(isclose(total["usdWithWaitFrom77"], estimate), "Acumulado histórico")
    check(
        0 < running < 5 and total["usdWithWaitFrom77"] < 100, "Presupuesto de cómputo"
    )
    check(total["reports"] == reports, "Versiones de informe incompatibles")
    check(len({x["sharedImageDigest"] for x in reports}) == 1, "Más de una imagen")
    check(
        total["verified"] and total["sharedServicesRestored"],
        "Sin constancia del cierre",
    )
    for key in [
        "steps",
        "networks",
        "presentations",
        "build",
        "usdByRun",
        "usdWithWait",
    ]:
        check(isclose(sum(r[key] for r in reports), total[key]), key)
    check(total["peak"] == max(r["peak"] for r in reports), "Simultaneidad")
    cards = read(root / "r170" / "Entrenamiento.json")
    verify_cpu_report(
        read(root / "nube" / "VerificacionCPU.json"), hashes["170"], cards
    )
    auxiliary = sum(x["steps"] for x in cards if x["family"] % 2)
    print(
        "Presentaciones adicionales para reconstrucción",
        auxiliary * 32, "alteradas y", auxiliary * 8, "directas",
    )
    stopped = [x["index"] for x in cards if x["steps"] < 4500]
    print("Redes que terminaron antes de los 4.500 pasos por tiempo", stopped)
    if not stopped:
        reductions = []
        for card in cards:
            history = card["history"]
            best = min(x["verification"] for x in history)
            earlier = min(x["verification"] for x in history if x["step"] <= 3000)
            check(earlier > 0, "Denominador de la comparación al paso 3.000")
            reductions.append(100 * (1 - best / earlier))
        late = sum(c["selected"] > 3000 for c in cards)
        last = sum(c["selected"] == 4500 for c in cards)
        print(f"{late} mínimos después del paso 3.000 y {last} justo al final.")
        print(
            "Reducción mediana de la pérdida de verificación en el mismo calendario "
            f"{median(reductions):.2f} % (rango {min(reductions):.2f}–{max(reductions):.2f} %)."
        )
    print(
        f"{total['networks']} redes, {total['steps']} pasos, pico estimado de {total['peak']} tareas GPU y USD {total['usdWithWait']:.4f} con esperas."
    )


if __name__ == "__main__":
    audit()
