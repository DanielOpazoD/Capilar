"""Diagnóstico de la cadena BGRA → H.264 → BGRA. Nunca da un T90 a una persona."""

import argparse
import json
import math
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TEMP = HERE.parents[1] / "build/ciclos384/camara386"


def validate(export):
    """Validación local del esquema 340, también en el paquete autónomo."""
    if not isinstance(export, dict):
        raise TypeError("Se necesita una calibración 340")
    for k in ("pairs", "dropped", "skipped", "gaps"):
        if type(export.get(k)) is not int or export[k] < 0:
            raise ValueError("Contadores de captura ausentes o negativos")
    rows = export.get("bins")
    if (
        export.get("schema") != "capilar-calibration-340"
        or export.get("windowMS") != 250
        or not 3 <= export["pairs"] <= 1200
        or not isinstance(rows, list)
        or not 1 <= len(rows) <= 160 * 13
    ):
        raise ValueError("Se requiere el archivo de calibración 340")
    keys = set()
    counts = [0] * 13
    for r in rows:
        if not isinstance(r, dict) or not all(
            type(r.get(k)) is int for k in ("zone", "block", "count")
        ):
            raise ValueError("Sección inválida")
        z, b, n = r["zone"], r["block"], r["count"]
        if (
            not (1 <= z <= 13 and 0 <= b < 160 and 3 <= n <= export["pairs"])
            or (z, b) in keys
        ):
            raise ValueError("Bloque inválido")
        keys.add((z, b))
        counts[z - 1] += n
        if counts[z - 1] > export["pairs"]:
            raise ValueError("Demasiadas ventanas")
        fields = ("cameraDelta", "movieDelta", "meanAbsoluteLoss")
        for k in fields:
            v = r.get(k)
            if (
                not isinstance(v, list)
                or len(v) != 3
                or any(type(x) not in (int, float) for x in v)
            ):
                raise ValueError("RGB inválido")
        a, m, d = (np.array(r[k], float) for k in fields)
        if not (
            np.all(abs(a) <= 255)
            and np.all(abs(m) <= 255)
            and np.all((0 <= d) & (d <= 510))
            and np.all(abs(a - m) <= d + 0.00151)
        ):
            raise ValueError("Pérdida incompatible")
    return rows


def compare_late(export, release):
    """Deltas ya emparejados por DirectCapture. No sumar ventanas solapadas."""
    if not math.isfinite(release) or not 0 <= release < 40:
        raise ValueError("Marca de retirada inválida")
    rows = validate(export)
    # El tiempo de bloque se refiere al final de cada ventana. Incluir solo
    # bloques cuyas ventanas completas caen en [6, 8] s en el reloj de cámara.
    blocks = [
        b
        for b in range(160)
        if b / 4 - 0.275 >= release + 6 and (b + 1) / 4 <= release + 8
    ]
    rows = [r for r in rows if r["block"] in blocks]
    zones = {z: sum(r["zone"] == z for r in rows) for z in range(1, 14)}
    data = {
        "blocks": len(blocks),
        "observedBins": len(rows),
        "possibleBins": len(blocks) * 13,
        "completeZones": sum(n == len(blocks) and n > 0 for n in zones.values()),
        "centerComplete": zones[7] == len(blocks) and len(blocks) > 0,
        "interruptionsInTake": any(export[k] for k in ("dropped", "skipped", "gaps")),
        "t90": None,
    }
    if not rows:
        return data
    # Cada zona/bloque aporta una observación. La métrica indica cuánto
    # se conserva del cambio medio con signo al guardar.
    a, b = (
        np.asarray([r[k][0] - r[k][1] for r in rows])
        for k in ("cameraDelta", "movieDelta")
    )
    signal = np.abs(a) >= 0.1
    faint = (~signal) & (np.abs(a) >= 0.01)
    data.update(
        faint=int(sum(faint)),
        faintNearZero=int(sum(faint & (abs(b) <= 0.1 * abs(a)))),
        faintReversed=int(sum(faint & (a * b < 0))),
        absDeltaError=float(np.mean(abs(a - b))),
        informative=int(sum(signal)),
        nearZero=int(sum(signal & (abs(b) <= 0.1 * abs(a)))),
        reversed=int(sum(signal & (a * b < 0))),
        belowThreshold=int(sum(~signal)),
    )
    return data


def crossing(times, colors, hz=30):
    # Solo para el fantoma, con marcas de fase y posición verdaderas conocidas.
    # Un segundo de reposo y otro de compresión sin oclusión.
    low, high = math.ceil(0.1 * hz), math.ceil(0.9 * hz)
    rest = np.median(colors[low:high], axis=0)
    pale = np.median(colors[hz + low : hz + high], axis=0)
    amp = rest - pale
    if np.any(amp < 2):
        return None, None
    value = np.median((colors[2 * hz :] - pale) / amp, axis=1)
    active = value >= 0.9
    length = 1 + math.ceil(hz * 7 / 30)
    yes = np.flatnonzero(
        np.convolve(active.astype(int), np.ones(length, dtype=int), "valid") == length
    )
    time = float(times[2 * hz + yes[0]] - 2) if len(yes) else None
    return time, value


def compact(source, path, hz):
    fmt = np.dtype([("us", "<u4"), ("delta", "<i2", (13,))])
    small = np.fromfile(path, dtype=fmt)
    if path.stat().st_size != 30 * 12 * hz or len(small) != 12 * hz:
        raise ValueError("Tamaño inválido")
    stamp = small["us"] / 1e6
    if (
        np.max(abs(stamp - np.arange(12 * hz) / hz)) > 1e-6
        or (small["delta"] == -32768).any()
    ):
        raise ValueError("Zona ausente o cuadro inválido")
    values = small["delta"].astype(float) / 64
    error = abs(source[:: 30 // hz] - source[0] - values)
    if np.max(error) > 0.5 / 64 + 1e-10:
        raise ValueError("Discrepancia al decodificar")
    return crossing(stamp, values, hz)[0]


def paired(row):
    scene = row["scene"]
    seconds, movie = (np.array(row[k]) for k in ("pts", "decoded"))
    direct, recorded = (np.array(row[k]) for k in ("sourceRG", "movieRG"))
    for sample in (direct, recorded):
        if (
            sample.shape != (360, 13)
            or not np.isfinite(sample).all()
            or np.max(abs(sample)) > 255
        ):
            raise ValueError("Fantoma inválido")
    for pts in (seconds, movie):
        if (
            pts.shape != (360,)
            or not np.isfinite(pts).all()
            or np.any(np.diff(pts) <= 0)
        ):
            raise ValueError("Secuencia no válida")
    if (
        np.max(abs(seconds - np.arange(360) / 30)) > 0.0001
        or np.max(abs(seconds - movie)) > 0.004
    ):
        raise ValueError("Desfase en el fantoma")
    if row["summary"]["pairs"] != 360:
        raise ValueError("Se perdieron cuadros")
    tc, c = crossing(seconds, direct)
    tm, m = crossing(movie, recorded)
    if c is None:
        raise ValueError("Faltó contraste en el estímulo")
    est = compare_late(row["summary"], 2.0)
    return {
        **scene,
        "bytes": row["bytes"],
        "maxOffsetMS": float(np.max(abs(seconds - movie)) * 1000),
        "truth": scene["t90"] if scene["ceiling"] == 1 else None,
        "restBias": float(np.median(recorded[3:27] - direct[3:27])),
        "paleBias": float(np.median(recorded[33:57] - direct[33:57])),
        "directCross": tc,
        "movCross": tm,
        "maeLatePP": float(np.mean(abs(c[180:240] - m[180:240])) * 100)
        if m is not None
        else None,
        "late340": est,
    }


def score(rows):
    count = len(rows)
    positives = [r for r in rows if r["truth"]]
    out = {
        "clips": count,
        "positive": len(positives),
        "stopped": count - len(positives),
        "maeLatePP": float(
            np.mean([r["maeLatePP"] for r in rows if r["maeLatePP"] is not None])
        ),
        "avgMbpsFile": float(np.mean([r["bytes"] * 8e-6 / 12 for r in rows])),
    }
    for key in ("directCross", "movCross"):
        diff = [abs(r[key] - r["truth"]) for r in positives if r[key] is not None]
        out[key] = {
            "crossed": len(diff),
            "withinHalf": sum(d < 0.5 for d in diff),
            "mae": float(np.mean(diff)) if diff else None,
            "falseCross": sum(r[key] is not None and not r["truth"] for r in rows),
        }
    out["late340"] = {
        k: sum(r["late340"][k] for r in rows)
        for k in (
            "observedBins",
            "informative",
            "nearZero",
            "reversed",
            "faint",
            "faintNearZero",
            "faintReversed",
        )
    }
    return out


def compact_score(rows):
    summary = {}
    unique = [r for r in rows if "compact" in r]
    for hz in (5, 10, 15, 30):

        def get(r, hz=hz):
            return r["compact"][str(hz)]

        diffs = [
            abs(r["truth"] - get(r))
            for r in unique
            if r["truth"] and get(r) is not None
        ]
        summary[str(hz)] = {
            "n": len(unique),
            "positive": sum(r["truth"] is not None for r in unique),
            "crossed": len(diffs),
            "mae": float(np.mean(diffs)) if diffs else None,
            "withinHalf": sum(d < 0.5 for d in diffs),
            "falseCross": sum(
                r["truth"] is None and get(r) is not None for r in unique
            ),
            "bytesFor40s": hz * 30 * 40,
        }
    return summary


def robust_reference(stamp, observed, witness, bound=0.1):
    """Testigo de luz separado, incertidumbre residual posterior a la retirada.
    La decisión no recibe el tiempo verdadero ni la clase del estímulo.
    """
    if (
        stamp.shape != (120,)
        or observed.shape != (120, 13)
        or witness.shape != (120,)
        or not np.isfinite(observed).all()
        or not np.isfinite(witness).all()
        or not np.isfinite(stamp).all()
        or not math.isfinite(bound)
        or bound < 0
        or np.any(abs(stamp - np.arange(120) / 10) > 1e-6)
    ):
        raise ValueError("Testigo no sincronizado")
    corrected = observed - witness[:, None]
    radius = np.where(stamp >= 2, bound, 0)[:, None]
    mid = crossing(stamp, corrected, 10)[0]
    early = crossing(stamp, corrected + radius, 10)[0]
    late = crossing(stamp, corrected - radius, 10)[0]
    status = "sin cruce en ambos extremos"
    value = None
    if early is not None:
        if late is None:
            status = "cruce incierto"
        elif early < 8 <= late:
            status = "lado incierto"
        elif early >= 8:
            status = "prolongado"
        elif late - early >= 1 - 1e-9:
            status = "tiempo incierto"
        else:
            status = "intervalo aceptado"
            value = (early + late) / 2
    return {
        "naive": mid,
        "first": early,
        "last": late,
        "status": status,
        "value": value,
    }


def witness_test(profile):
    fmt = np.dtype([("us", "<u4"), ("delta", "<i2", (13,))])
    small = np.fromfile(profile, dtype=fmt)
    stamp = small["us"] / 1e6
    values = small["delta"].astype(float) / 64
    ramp = np.clip((stamp - 2) / 8, 0, 1)
    observed = values + 0.10 * ramp[:, None]
    return {
        str(level): robust_reference(stamp, observed, level * ramp)
        for level in (0.0, 0.10, 0.20, -0.10)
    }


def witness_score(rows):
    unique = [r for r in rows if "witness" in r]
    out = {}
    for k in unique[0]["witness"]:
        estimates = [(r["truth"], r["witness"][k]) for r in unique]
        out[k] = {
            "naiveWithinHalf": sum(
                y is not None and s["naive"] is not None and abs(s["naive"] - y) < 0.5
                for y, s in estimates
            ),
            "naiveFP": sum(y is None and s["naive"] is not None for y, s in estimates),
            "point": sum(
                y is not None and s["value"] is not None for y, s in estimates
            ),
            "withinHalf": sum(
                y is not None and s["value"] is not None and abs(s["value"] - y) < 0.5
                for y, s in estimates
            ),
            "falseCross": sum(
                y is None and (s["value"] is not None or s["status"] == "prolongado")
                for y, s in estimates
            ),
            "wrongSide": sum(
                y is not None and s["status"] == "prolongado" for y, s in estimates
            ),
            "uncertain": sum(
                s["status"] in ("lado incierto", "tiempo incierto", "cruce incierto")
                for _, s in estimates
            ),
        }
    return out


def drift_test(profile):
    """Perturbación artificial aplicada a la señal compacta de 10 Hz."""
    fmt = np.dtype([("us", "<u4"), ("delta", "<i2", (13,))])
    small = np.fromfile(profile, dtype=fmt)
    stamp = small["us"] / 1e6
    values = small["delta"].astype(float) / 64
    # Una deriva compartida en las trece zonas. En el segundo 8 alcanza
    # la magnitud indicada en niveles R−G, luego se mantiene.
    ramp = np.clip((stamp - 2) / 8, 0, 1)[:, None]
    return {
        str(amount): crossing(stamp, values + ramp * amount, 10)[0]
        for amount in (-0.25, -0.10, 0.10, 0.25)
    }


def sensitivity(rows):
    unique = [r for r in rows if "drift" in r]
    out = {}
    for k in unique[0]["drift"]:
        out[k] = {
            "positive": sum(r["truth"] is not None for r in unique),
            "withinHalf": sum(
                r["truth"] is not None
                and r["drift"][k] is not None
                and abs(r["drift"][k] - r["truth"]) < 0.5
                for r in unique
            ),
            "falseCross": sum(
                r["truth"] is None and r["drift"][k] is not None for r in unique
            ),
        }
    return out


def pilot(folder=TEMP):
    rows = []
    for t, double, amp, ceiling in product(
        [6.4, 7.6], [False, True], [6.0, 18.0], [1.0, 0.895]
    ):
        anchor = None
        for mbps in (12, 2):
            name = f"{t}-{ceiling}-{amp}-{str(double).lower()}-{mbps}.json"
            row = json.loads((folder / name).read_text())
            if row["scene"] != {
                "t90": t,
                "double": double,
                "amplitude": amp,
                "ceiling": ceiling,
                "mbps": mbps,
            }:
                raise ValueError("Estímulo incorrecto")
            if anchor is not None and row["sourceRG"] != anchor:
                raise ValueError(
                    "Las dos codificaciones deben partir de las mismas señales directas"
                )
            anchor = row["sourceRG"]
            item = paired(row)
            if mbps == 12:
                item["compact"] = {
                    str(hz): compact(
                        np.asarray(anchor),
                        (folder / name).with_suffix(f".{hz}.bin"),
                        hz,
                    )
                    for hz in (5, 10, 15, 30)
                }
                item["witness"] = witness_test((folder / name).with_suffix(".10.bin"))
                item["drift"] = drift_test((folder / name).with_suffix(".10.bin"))
            rows.append(item)
    return {
        "schema": "capilar-phantom-386",
        "all": score(rows),
        "profiles": compact_score(rows),
        "drift": sensitivity(rows),
        "witness": witness_score(rows),
        "groups": {
            f"{k}={v}": score([r for r in rows if r[k] == v])
            for k in ("t90", "amplitude", "double", "mbps")
            for v in sorted({r[k] for r in rows})
        },
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibracion340", type=Path)
    parser.add_argument("--retirada", type=float)
    args = parser.parse_args()
    if args.calibracion340 is not None:
        if args.retirada is None:
            parser.error("Indica --retirada en segundos desde el inicio del archivo")
        if args.calibracion340.stat().st_size > 2_000_000:
            parser.error("Archivo demasiado grande")
        try:
            result = compare_late(
                json.loads(args.calibracion340.read_text()), args.retirada
            )
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            IndexError,
            OverflowError,
        ):
            parser.error("Calibración temporal o instante de retirada inválidos")
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        if args.retirada is not None:
            parser.error("Usa --retirada solo para una calibración")
        result = pilot()
        (HERE / "Camara386.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n"
        )
        print(result["all"])


if __name__ == "__main__":
    main()
