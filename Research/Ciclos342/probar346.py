"""Aplicación ciega y unión posterior por identificador de película."""

import csv
import json
import sys

import numpy as np

from conjunto344 import arrays, blinded, lights, records
from lector346 import coef, policy, verify
from politica346 import decide, predict
from tejido343 import HERE, B, features, realign


def bases(tag, rows):
    if tag == "archivo":
        items = json.loads((B.parent / "ciclos336/predicciones.json").read_text())
        q = {r["key"]: r for r in items}
        with (HERE.parent / "Ciclos336/Tomas340.csv").open() as f:
            old = {r["key"]: r for r in csv.DictReader(f)}
        out = []
        for r in rows:
            a = q[r["key"]]
            h = old[r["key"]]
            assert h["sha"] == r["sha"] and (
                h["T"] == "" if r["T"] is None else float(h["T"]) == r["T"]
            )
            for field in ("t90", "at", "onset", "lo", "hi"):
                value = h["334R_" + field]
                assert (float(value) if value else None) == (a["334R"] or {}).get(field)
            assert (int(h["side334R"]) if h["side334R"] else None) == a["side334R"]
            out.append((a["334R"], a["side334R"]))
        return out
    out = []
    for r in rows:
        j = json.loads((B / "base" / (r["key"] + ".json")).read_text())
        if j["sha"] != r["sha"]:
            raise ValueError("Caché de otra película")
        out.append((j["base"], j["side"]))
    return out


def decisions(priors, z, p, cfg):
    # Ninguna verdad programada ni clave de mano entra en la política.
    result = []
    for i, (base, side) in enumerate(priors):
        za = {k: z[k][i] for k in ("valid", "start", "support", "conflict")}
        pa = {k: p[k][i] for k in ("score", "t")}
        result.append(decide(base, side, za, pa, cfg))
    return result


def diagnostics(rows, obs, z, p):
    # Solo tras aplicar los lectores. El gradiente de cámara del generador se expresa en x.
    oracle = []
    for r, a in zip(rows, obs, strict=True):
        gain = lights(r, a["start"]) if a else np.zeros((38, 3))
        if a and r["light"] == "gradiente":
            rel = a["center"][1:, 0:1] / 47 - 0.5
            gain = 100 * np.log(1 + (np.exp(gain / 100) - 1) * (1 + 0.90 * rel))
        oracle.append(gain)
    oracle = np.stack(oracle)

    def clock_with(g):
        x = np.stack(
            [
                features(a, b)[0] if a else np.zeros_like(z["x"][0])
                for a, b in zip(obs, g, strict=True)
            ]
        )
        return predict({"x": x})["t"]

    # Desplazar un bloque entero de cinco películas. Se conserva el papel de cada variante.
    other = np.roll(z["gain"], 5, axis=0)
    assert all(rows[i]["seed"] != rows[i - 5]["seed"] for i in range(len(rows)))
    calc = {"oracle": clock_with(oracle), "permuted": clock_with(other)}
    for label, source in (
        ("flat", np.zeros_like(oracle)),
        ("outer", z["ext"]),
        ("phalanx", z["shaft"]),
        ("fused", z["gain"]),
    ):
        d = source - oracle
        calc["color_" + label] = np.abs(d).mean((1, 2))
        calc["chroma_" + label] = np.abs(d[:, :, 1] - d[:, :, 0]).mean(1)
    for k, name in [("latent", "latent"), ("ideal", "optical")]:
        ref = np.stack(
            [
                realign(r[k], a["start"] - r["start"]) if a else np.zeros(38)
                for a, r in zip(obs, rows, strict=True)
            ]
        )
        calc[k + "Error"] = abs(p[name] - ref).mean(1)
    return calc


def run(tag):
    verify()
    rows = records(tag)
    obs = blinded(rows)
    targets = bases(tag, rows)
    z = arrays(obs, coef())
    p = predict(z)
    cfg = policy()
    decisions1 = decisions(targets, z, p, cfg["corrected"])
    if tag == "examen":
        raw = predict(z, False)
        bare = decisions(targets, z, raw, cfg["direct"])
        zs = arrays(obs, coef(), True)
        altered = decisions(targets, zs, predict(zs), cfg["corrected"])
        diag = diagnostics(rows, obs, z, p)
    data = []
    for i, r in enumerate(rows):
        available = bool(z["valid"][i])
        rec = {
            k: r[k]
            for k in (
                "key",
                "seed",
                "family",
                "band",
                "glove",
                "start",
                "T",
                "limit",
                "crf",
                "arm",
                "sha",
                "raw",
            )
        }
        rec.update(
            set=tag,
            case=r.get(
                "case",
                "llega" if r["T"] else "nula" if r["family"] == "nula" else "detenida",
            ),
            light=r.get("light", r.get("camera")),
            contrast=r.get("contrast", 1),
            valid=available,
        )
        if tag == "examen":
            decisions1[i]["directo"] = bare[i]["libre"]
            decisions1[i]["trampa"] = altered[i]["estricto"]
            rec.update({k: float(a[i]) if available else None for k, a in diag.items()})
            rec.update(clockRaw=float(raw["t"][i]) if available else None)
            for key in ("pair", "pair0"):
                rec[key] = None
            if i % 5 in (0, 2):
                a, b = rows[i : i + 2]
                assert a["raw"] == b["raw"] and a["T"] == b["T"]
                if available and z["valid"][i + 1]:
                    for src, key in (("gr", "pair"), ("gr0", "pair0")):
                        rec[key] = float(abs(z[src][i] - z[src][i + 1]).mean())
        for k in ("start", "support", "conflict"):
            rec["estimated_" + k] = float(z[k][i]) if available else None
        for k in ("t", "score", "disp"):
            rec["net_" + k] = float(p[k][i]) if available else None
        for mode, v in decisions1[i].items():
            for k in ("t", "at", "side"):
                rec[mode + "_" + k] = (v or {}).get(k)
        data.append(rec)
    verify()
    assert (
        len(data)
        == len({r["key"] for r in data})
        == {"archivo": 850, "examen": 500}[tag]
    )
    with (HERE / ("Archivo346.csv" if tag == "archivo" else "Examen346.csv")).open(
        "w", newline=""
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(tag, len(data), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["examen", "archivo"]:
        run(name)
