"""Tablas para lectura humana. Suma únicamente réplicas de una misma exposición."""

import csv
import json
from pathlib import Path

import numpy as np

from banco644 import CAMERAS, WORK
from evaluar649 import BASE


def read(work, cycle, winner):
    with (work / f"Predicciones{cycle}.csv").open() as file:
        for row in csv.DictReader(file):
            yield (
                row["condicion"],
                row["origen"],
                row["grupo"],
                row["caso"],
                float(row["T90"] or "nan"),
                float(row[BASE] or "nan"),
                float(row[winner] or "nan"),
            )


def stats(key, df, model, winner):
    target = df["t"]
    mask = np.isfinite(target)
    if key == "6-8":
        mask &= target >= 6.0
    elif key == "7.5-8":
        mask &= target >= 7.5
    earlier, newer = df["prev"], df["pred"]
    old, new = np.isfinite(earlier), np.isfinite(newer)
    t = earlier if model == BASE else newer
    emit = np.isfinite(t)
    errors = abs(t - target)
    hit = mask & (errors < 0.5)
    both = mask & old & new
    latest = mask & new & ~old
    withdrawn = mask & old & ~new
    row = {
        "lector": model,
        "tramo": key,
        "llegadas": mask.sum(),
        "cifras": (mask & emit).sum(),
        "aciertos": hit.sum(),
        "cobertura_pct": (mask & emit).sum() * 100 / mask.sum(),
        "aciertos_pct": hit.sum() * 100 / mask.sum(),
        "mae_s": float(errors[mask & emit].mean()) if (mask & emit).any() else None,
        "comunes": both.sum(),
        "mae_comunes_s": float(errors[both].mean()) if both.any() else None,
        "nuevas": latest.sum() if model == winner else 0,
        "aciertos_nuevas": (latest & hit).sum() if model == winner else 0,
        "retiradas": withdrawn.sum() if model == winner else 0,
        "aciertos_retirados": (withdrawn & (abs(earlier - target) < 0.5)).sum()
        if model == winner
        else 0,
    }
    if key == "total":
        late = df["case"] == "pendiente"
        control = ~np.isfinite(target) & ~late
        row.update(
            controles=control.sum(),
            fp=(control & emit).sum(),
            fp_nuevos=(control & emit & ~old).sum(),
            pendientes=late.sum(),
            anticipaciones=(late & emit).sum(),
            anticipaciones_nuevas=(late & emit & ~old).sum(),
        )
    return row


def stability(arr):
    arrivals = arr[arr["case"] == "llega"]
    series = [arrivals[arrivals["camera"] == c] for c in CAMERAS]
    for other in series[1:]:
        np.testing.assert_array_equal(series[0]["id"], other["id"])
        np.testing.assert_array_equal(series[0]["t"], other["t"])
    if len(np.unique(series[0]["id"])) != len(series[0]):
        raise ValueError("Familia repetida en una exposición")
    truth = series[0]["t"]
    before, after = [np.stack([s[k] for s in series]) for k in ("prev", "pred")]
    old, new = np.isfinite(before), np.isfinite(after)
    ok1, ok2 = (abs(x - truth) < 0.5 for x in (before, after))
    joint = old & new
    three = joint.all(0)
    out = {
        "familias": len(truth),
        "conAlgunaAlta": int((new & ~old).any(0).sum()),
        "conAlgunaBaja": int((old & ~new).any(0).sum()),
        "deNingunaACifra": int((~old.any(0) & new.any(0)).sum()),
        "deCifraANinguna": int((old.any(0) & ~new.any(0)).sum()),
        "aciertosComunesGanados": int((joint & ok2 & ~ok1).sum()),
        "aciertosComunesPerdidos": int((joint & ok1 & ~ok2).sum()),
        "comunesEnTres": int(three.sum()),
    }
    for tag, times, hits in (("antes", before, ok1), ("despues", after, ok2)):
        out[tag] = {
            "aciertosEnTres": int(hits.all(0).sum()),
            "cifrasEnTres": int(np.isfinite(times).all(0).sum()),
            "rangoMedioComun_s": float(np.ptp(times[:, three], axis=0).mean())
            if three.any()
            else None,
        }
    return out


def write(work=WORK, stage=649):
    end = stage + 1
    work = Path(work)
    winner = json.loads((work / f"Adopcion{end}.json").read_bytes())["lector"]
    dtype = [
        ("camera", "U10"),
        ("source", "U12"),
        ("id", "i8"),
        ("case", "U12"),
        ("t", "f8"),
        ("prev", "f8"),
        ("pred", "f8"),
    ]
    groups = {
        str(k): np.array(list(read(work, k, winner)), dtype=dtype) for k in (stage, end)
    }
    if np.intersect1d(*[g["id"] for g in groups.values()]).size:
        raise ValueError("Se repitieron familias entre las dos etapas")
    groups["conjunto"] = np.concatenate(list(groups.values()))
    per_family = {k: stability(a) for k, a in groups.items()}
    per_family["general"] = stability(
        groups["conjunto"][groups["conjunto"]["source"] == "general"]
    )
    (work / f"Estabilidad{end}.json").write_text(
        json.dumps(per_family, indent=2, allow_nan=False) + "\n"
    )
    lines = []
    for stage, arr in groups.items():
        for c in CAMERAS:
            by_camera = arr[arr["camera"] == c]
            for source in ("total", "general", "otrasLuces", "copias"):
                sub = (
                    by_camera
                    if source == "total"
                    else by_camera[by_camera["source"] == source]
                )
                if len(sub) != 8 * len(np.unique(sub["id"])):
                    raise ValueError("Emparejamiento roto")
                for segment in ("total", "6-8", "7.5-8"):
                    for model in dict.fromkeys((BASE, winner)):
                        row = stats(segment, sub, model, winner)
                        if row.get("fp_nuevos") or row.get("anticipaciones_nuevas"):
                            raise ValueError("Veto por nuevas alarmas")
                        lines.append(
                            {"ensayo": stage, "exposicion": c, "origen": source, **row}
                        )
    with (work / f"Balance{end}.csv").open("w", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=list(lines[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)


if __name__ == "__main__":
    write()
