"""Ensayo de recortes del banco de 372. Las etiquetas solo construyen y puntúan ventanas."""

import argparse
import json
import time
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

from cortos381 import analyze, inspect, read

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build"
SOURCE = BUILD / "ciclos372" / "banco"
WORK = BUILD / "ciclos378" / "cortos"
CACHE = WORK / "clips"
WINDOWS = {
    "breve": (-1.1, 2.4),
    "minima": (-0.7, 2.4),
    "extendida": (-1.1, 6.0),
    "entrada": (-3.8, -0.15),
    "posterior": (0.8, 4.3),
}


def samples():
    rows = []
    for path in sorted((SOURCE / "meta").glob("*.json")):
        rows.extend(json.loads(path.read_text()))
    assert len(rows) == 840 and len({r["seed"] for r in rows}) == 140
    return rows


def group(row):
    seed = row["seed"]
    return (
        "desarrollo" if seed % 1000 <= (5 if seed < 29204000 else 20) else "comparacion"
    )


def fetch(row):
    src = SOURCE / "clips" / (row["key"] + ".mp4")
    dest = CACHE / (row["key"] + ".npz")
    if sha256(src.read_bytes()).hexdigest() != row["sha"]:
        raise ValueError("Archivo ajeno al banco")
    if not dest.is_file():
        CACHE.mkdir(exist_ok=True, parents=True)
        t, x = read(src, limit=row["start"] + 6.15 + 1e-6)
        np.savez(dest, t=t, x=x, sha=row["sha"])
    with np.load(dest, allow_pickle=False) as f:
        assert f["sha"].item() == row["sha"]
        return f["t"], f["x"]


def window(t, x, start, name):
    left, right = WINDOWS[name]
    chosen = (t >= start + left - 1e-6) & (t <= start + right + 1e-6)
    return t[chosen], x[chosen]


def process(r):
    t, x = fetch(r)
    out = {}
    for name in WINDOWS:
        u, a = window(t, x, r["start"], name)
        d = inspect(u, a)
        truth = r["start"] - u[0]
        release = u[0] <= r["start"] <= u[-1]
        visible = bool(release and r["T"] and (u[-1] + 1e-6 >= r["start"] + r["T"]))
        err = (
            None
            if not release or d["retirada_s"] is None
            else float(d["retirada_s"] - truth)
        )
        out[name] = dict(d, presente=bool(release), alcanzado=visible, error_s=err)
    return {
        "mano": r["seed"],
        "clave": r["key"],
        "tipo": r["case"],
        "guante": r.get("glove"),
        "ventanas": out,
    }


def summary(items, name):
    rr = [d["ventanas"][name] for d in items]
    signed = np.array([r["error_s"] for r in rr if r["error_s"] is not None])
    count = lambda k: sum(int(r[k]) for r in rr)
    return {
        "n": len(rr),
        "con_retirada": count("presente"),
        "propuestas": sum(r["retirada_s"] is not None for r in rr),
        "aciertos_100ms": int((abs(signed) < 0.1).sum()),
        "error_medio_s": round(float(abs(signed).mean()), 5) if len(signed) else None,
        "p95_s": round(float(np.quantile(abs(signed), 0.95)), 5)
        if len(signed)
        else None,
        "falsas_retiradas": sum(
            r["retirada_s"] is not None and not r["presente"] for r in rr
        ),
        "visibles": count("seguimiento"),
        "cruces_en_recorte": count("alcanzado"),
        "apoyos": count("apoyo_final"),
        "apoyos_espurios": sum(r["apoyo_final"] and not r["alcanzado"] for r in rr),
        "t90_emitidos": sum(r["t90_s"] is not None for r in rr),
        "estados": dict(Counter(r["estado"] for r in rr)),
    }


def signature():
    return {
        p.name: sha256(p.read_bytes()).hexdigest()
        for p in (HERE / "cortos381.py", HERE / "evaluar381.py")
    }


def selected(name):
    source = [r for r in samples() if group(r) == name]
    if name == "desarrollo":
        assert len(source) == 200
        return source
    groups = {}
    for row in source:
        groups.setdefault(row["seed"], []).append(row)
    assert len(groups) == 110
    out = []
    for seed, rr in groups.items():
        if len(rr) == 16:
            # Rotar luz y duración por mano, sin consultar decisiones ni cifras.
            a = seed % 4
            rr = [rr[a + 4 * ((seed // 4) % 2)], rr[8 + a]]
        assert len(rr) == 2 and {r["case"] for r in rr} == {"llega", "detenida"}
        out += rr
    return out[::2] + out[1::2]


def run(name):
    WORK.mkdir(exist_ok=True, parents=True)
    source = selected(name)
    start = time.monotonic()
    output = []
    for i, r in enumerate(source):
        output.append(process(r))
        if (i + 1) % 40 == 0:
            print(name, i + 1, round(time.monotonic() - start, 1), flush=True)
    data = {"huella": signature(), "casos": output}
    (WORK / f"{name}.json").write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False)
    )
    print(name, {k: summary(output, k)["aciertos_100ms"] for k in WINDOWS})


def stability(items):
    pairs = [[r["ventanas"][key] for key in ("breve", "extendida")] for r in items]
    diffs = [
        abs(a["retirada_s"] - b["retirada_s"])
        for a, b in pairs
        if a["retirada_s"] is not None and b["retirada_s"] is not None
    ]
    return {
        "comunes": len(diffs),
        "cambios_mayores_100ms": sum(x > 0.1 for x in diffs),
        "mayor_cambio_s": max(diffs, default=None),
        "solo_breve": sum(
            a["retirada_s"] is not None and b["retirada_s"] is None for a, b in pairs
        ),
        "solo_extendida": sum(
            b["retirada_s"] is not None and a["retirada_s"] is None for a, b in pairs
        ),
    }


def report(video=None):
    result = {"huella": signature(), "ventanas_s": WINDOWS}
    prior = set()
    for g in ("desarrollo", "comparacion"):
        data = json.loads((WORK / f"{g}.json").read_text())
        assert result["huella"] == data["huella"]
        items = data["casos"]
        assert [r["clave"] for r in items] == [r["key"] for r in selected(g)]
        hands = {r["mano"] for r in items}
        assert not prior & hands
        prior.update(hands)
        result[g] = {
            "manos": len(hands),
            "videos": len(items),
            "detalle": {k: summary(items, k) for k in WINDOWS},
            "estabilidad": stability(items),
            "breve_por_operador": {
                k: summary([r for r in items if r["guante"] == v], "breve")
                for k, v in [("guante", True), ("sin_guante", False)]
            },
            "tipos": dict(Counter(r["tipo"] for r in items)),
        }
    assert len(prior) == 140
    if video is not None:
        result["real"] = analyze(video)
    (HERE / "Resumen381.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("etapa", choices=["desarrollo", "comparacion", "informe"])
    p.add_argument("--video", type=Path)
    args = p.parse_args()
    if args.etapa == "informe":
        report(args.video)
    else:
        run(args.etapa)
