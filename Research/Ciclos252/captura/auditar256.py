#!/usr/bin/env python3
"""Verificación independiente del banco 256 con la biblioteca estándar de Python."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
# Exclusivamente los estímulos de RegionalCaptureTest.swift.
INPUTS = {
    "plano": "58b5c8f83c42186d594e32c332e54d85239ffd0bd589339a2266cfe9985a974d",
    "debil": "5826f49cb0de34c3b4cb540cee063a588648971d7a6b018a76e4c402bcb76bb7",
    "alto": "5f07895ce18e45c76bf185127ca9a6a121a1bf397d135bec47f6dea33273175d",
    "cruce": "85256ecd2582083276292fdbeaf9442bd7d7466bf34740c7673a346234279acc",
    "detencion": "d59d2a3e865ca271915963b9805a7ce6dc6722e350100d576020d4efc4f38a23",
}
INPUTS.update(bajaTasa=INPUTS["alto"], repeticion=INPUTS["cruce"])


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def contrast(frame, ref, pixels):
    zones = frame["colors"]
    if any(20 * (c["greenHigh"] + c["greenLow"]) >= pixels or c["g"] <= 0
           for c in zones[:5] + [zones[ref]]):
        return None
    return 2.2 * math.log(sorted(c["g"] for c in zones[:5])[2] / zones[ref]["g"])


def calculate(report, ref_name):
    ref = {"near": 5, "far": 6}[ref_name]
    s = dict(reference=ref_name, valid=0, windows=0, informative=0, weakened=0, reversed=0)
    history, errors, losses = [], [], []
    for a, b in zip(report["direct"], report["decoded"]):
        t, tau = a["us"], b["us"]
        u, v = (contrast(frame, ref, report["pixelsPerRegion"]) for frame in (a, b))
        if history and max(t - history[-1][0], tau - history[-1][1]) > 50000:
            history.clear()
        if u is None or v is None:
            history.clear()
            continue
        errors.append(abs(u - v))
        history = [h for h in history if t - h[0] <= 275000]
        history.append((t, tau, u, v))
        eligible = [h for h in history if t - h[0] >= 225000]
        if not eligible:
            continue
        start, _, u0, v0 = min(eligible, key=lambda h: abs(t - h[0] - 250000))
        s["windows"] += 1
        du, dv = u - u0, v - v0
        if abs(du) < 0.010:
            continue
        s["informative"] += 1
        s["reversed"] += du * dv < 0
        loss = abs(du) - math.copysign(1, du) * dv
        if loss >= 0.25 * abs(du):
            s["weakened"] += 1
            losses.append((loss, dict(fromUS=start, toUS=t, direct=du, decoded=dv)))
    if losses:
        s["worst"] = max(losses, key=lambda item: item[0])[1]
    if errors:
        s.update(valid=len(errors), meanAbsoluteError=mean(errors))
    return s


def verify(a, b, key="Informe"):
    if isinstance(a, dict):
        require(a.keys() == b.keys(), key)
        for k in a:
            verify(a[k], b[k], key + "." + k)
    elif isinstance(a, float):
        require(math.isclose(a, b, abs_tol=1e-11), key)
    else:
        require(a == b, key)


def validate(name, report):
    direct, decoded = report["direct"], report["decoded"]
    require(digest(json.dumps(direct, sort_keys=True).encode()) == INPUTS[name], name)
    require(len(direct) == len(decoded), "Parejas")
    expected = dict(width=1080, height=1920, version=256, pixelsPerRegion=1521,
                    cameraDrops=0, unlocked=0, gaps=0, redWarnings=0,
                    bitrate=2000000 if name == "bajaTasa" else 12000000)
    for k, v in expected.items():
        require(report[k] == v, k)
    require([z["name"] for z in report["regions"]] == [
        "center", "topLeft", "topRight", "bottomLeft", "bottomRight", "near", "far"], "Zonas")
    last = -1
    for i, (a, b) in enumerate(zip(direct, decoded)):
        require(a["us"] == round((i * 2000 + i % 5) * 1e6 / 60000), "PTS")
        require(set(b) == {"us", "colors"} and last < b["us"] <= last + 50000, "Orden")
        last = b["us"]
        require(len(b["colors"]) == len(a["colors"]) == 7, "Número de regiones")
        for c in b["colors"]:
            require(c.keys() == a["colors"][0].keys(), "Campos RGB")
            require(all(0 <= c[k] <= 255 for k in "rgb"), "Rango RGB")
            require(all(0 <= c[k] <= 1521 for k in ("redHigh", "greenHigh", "greenLow")), "Recorte")
    offset = max(abs(a["us"] - b["us"]) for a, b in zip(direct, decoded))
    require(offset == report["maximumOffsetUS"] <= 4000, "Desfase")
    out = dict(pairs=len(direct), maximumOffsetUS=offset, bitrate=report["bitrate"])
    for ref in ("near", "far"):
        stats = calculate(report, ref)
        verify(stats, report[ref], name + "." + ref)
        out[ref] = report[ref]
    return out


def tail(bank):
    """La separación es entre dos estímulos conocidos, sin estimar tiempos."""
    data = {}
    for lo, hi in [(0, 7), (7.64, 8), (8, 9), (9, 10)]:
        idx = [i for i, f in enumerate(bank["cruce"]["direct"]) if lo <= f["us"]/1e6 < hi]
        series = {}
        for mode in ("direct", "decoded"):
            a, b, c = [[contrast(bank[name][mode][i], 6, 1521) for i in idx]
                       for name in ("cruce", "detencion", "repeticion")]
            series[mode] = [y - x for x, y in zip(a, b)]
            series[mode + "RepeatMAE"] = mean(abs(z-x) for x, z in zip(a, c))
        a, b = series["direct"], series["decoded"]
        if lo == 0:
            require(all(x == 0 for x in a), "Prefijo compartido")
        data[f"{lo}-{hi}"] = dict(pairs=len(idx), direct=round(mean(a), 10),
            decoded=round(mean(b), 10), positiveDirect=sum(x > 0 for x in a),
            positiveDecoded=sum(x > 0 for x in b),
            deltaMAE=round(mean(abs(x-y) for x, y in zip(a, b)), 10),
            repeatMAE=round(series["decodedRepeatMAE"], 10))
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ensayos", type=Path, help="Revisar otra ejecución sintética del banco")
    p.add_argument("--guardar", action="store_true", help="Guardar la auditoría en esa carpeta de ensayos")
    args = p.parse_args()
    folder = args.ensayos or HERE
    archive, results = folder / "Ensayos.json.gz", folder / "Resultados.json"
    if args.ensayos:
        bank = {name: json.loads((folder / (name + ".json")).read_bytes()) for name in INPUTS}
        data = gzip.compress(json.dumps(bank, sort_keys=True, separators=(",", ":")).encode(), mtime=0)
    else:
        require(not args.guardar, "Se requiere --ensayos para guardar")
        data = archive.read_bytes()
        bank = json.loads(gzip.decompress(data))
    require(bank.keys() == INPUTS.keys(), "Estímulos inesperados")
    summary = {name: validate(name, bank[name]) for name in INPUTS}
    out = dict(sha256=digest(data), pairs=sum(r["pairs"] for r in summary.values()),
               cases=summary, tail=tail(bank))
    if args.guardar:
        archive.write_bytes(data)
        results.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    if not args.ensayos:
        verify(out, json.loads(results.read_bytes()))
    print(out["pairs"], "parejas comprobadas. Ventanas con referencia lejana")
    for name, item in summary.items():
        s = item["far"]
        print(name, s["informative"], "evaluables,", s["weakened"], "debilitadas,", s["reversed"], "invertidas")
    print(json.dumps(out["tail"], indent=2))


if __name__ == "__main__":
    main()
