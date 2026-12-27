"""Auditoría del residuo y del cruce óptico en las 73.728 tomas generales.

Cargar entorno.sh desde Ciclos666 y ejecutar este archivo. Solo consume
matrices históricas de 660 y no interviene en el lector ni su selección.
"""

import csv
from pathlib import Path

import banco660 as bank
import color660 as color
import numpy as np
import optica659 as optics
from adversario618 import adapt
from banco630 import derive
from objetivo608 import family

DEST = Path(__file__).resolve().parents[2] / "build/ciclos666/Calibracion666.csv"
CAMERAS = ("base", "tono", "deriva")


def verify(ids, target, digests, maps, labels):
    """Verificar el mapa ideal y la identidad de cada exposición con sus señales."""
    ix = [color.FIELDS.index("patch_" + key) for key in color.PROFILE]
    for j, seed in enumerate(ids):
        engine, shift = optics.generator(seed)
        scenes, ref = family(engine, seed, shift)
        z = np.stack([x[3] for x in scenes]).astype("f")
        if not np.array_equal(ref, target[j]) or optics._digest(z) != digests[j]:
            raise ValueError(f"Cambió la simulación {seed}")
        slot = slice(j * 8, j * 8 + 8)
        if any(
            (r["caso"], r["verdad"] or 0) != (item[0], item[1])
            for r, item in zip(labels[slot], scenes, strict=True)
        ):
            raise ValueError("Orden o T90 incompatible")
        for cam, a in zip(
            CAMERAS, (z, adapt(z, seed).astype("f"), derive(z, seed)[0]), strict=True
        ):
            d = a[:, :, :13].mean(2, dtype=float) - a[:, :, 13:].mean(2, dtype=float)
            patch = d[:, 20:] - d[:, :20].mean(1, keepdims=True)
            np.testing.assert_allclose(
                color.profile(patch), maps[cam][slot][:, ix], atol=1e-8, rtol=1e-7
            )


def ideal_clocks(target):
    """Dos agregaciones del mapa tisular exacto, sin recibir el motor ni su T90."""
    a = np.linalg.norm(target[:, :81].astype(float), axis=-1)
    valid = (a[:, 0] > 0).all(1)
    a[~valid] = 1.0
    weighted = a.sum(2) / a[:, :1].sum(2)
    equal = (a / a[:, :1]).mean(2)

    def first(curve):
        hit = curve <= 0.1
        return np.where(valid & hit.any(1), hit.argmax(1) / 10, np.nan)

    return {
        "weighted_time": first(weighted),
        "equal_time": first(equal),
        "both_time": first(np.maximum(weighted, equal)),
    }


def read(split):
    ids = optics.seeds(*bank.SPLITS[split])
    target, hashes = optics._reference(optics._cache(bank.WORK, split), ids)
    expected = [(i, k) for i in ids for k in optics.CASES]
    assert len(ids) == 768
    maps = {}
    reference = None
    for cam in CAMERAS:
        name = split + cam
        meta = bank.rows(name)
        mask = np.array([r["origen"] == "general" for r in meta])
        rows = [r for r in meta if r["origen"] == "general"]
        if [(r["grupo"], r["caso"]) for r in rows] != expected:
            raise ValueError("Cambió el orden de grupos o variantes")
        if reference is not None and reference != rows:
            raise ValueError("La exposición cambió la referencia")
        reference = rows
        maps[cam] = np.load(bank.WORK / f"{name}_color.npy", allow_pickle=False)[mask]
        if (
            maps[cam].shape != (len(rows), len(color.FIELDS))
            or not np.isfinite(maps[cam]).all()
        ):
            raise ValueError("Faltan características de color")
    verify(ids, target, hashes, maps, reference)
    ideal = color.profile(target.reshape(-1, 101, 13, 3).mean(2))
    extra = ideal_clocks(target.reshape(-1, 101, 13, 3))
    for cam, x in maps.items():
        out = {
            **extra,
            "camera": np.full(len(reference), cam),
            "case": np.array([r["caso"] for r in reference]),
            "t90": np.array([r["verdad"] or np.nan for r in reference]),
        }
        for key in ("end", "time", "amp"):
            out["ideal_" + key] = ideal[:, color.PROFILE.index(key)]
            for source in ("patch", "hybrid"):
                col = source + "_" + key
                out[col] = x[:, color.FIELDS.index(col)]
        yield out


def stats(data):
    mask = data["case"] == "llega"
    control = ~mask & (data["case"] != "pendiente")
    groups = {
        "todas": np.ones(len(mask), dtype=bool),
        "con_tejido": data["ideal_amp"] > 0.05,
        "llega_menos_6": data["t90"] < 6,
        "llega_6_a_8": data["t90"] >= 6,
        "llega_7_5_a_8": data["t90"] >= 7.5,
        "control": control,
        **{k: data["case"] == k for k in optics.CASES},
    }
    for camera in ("conjunto", *CAMERAS):
        population = (
            data["camera"] == camera if camera != "conjunto" else groups["todas"]
        )
        for name, group in groups.items():
            take = population & group
            measured = data["hybrid_end"][take]
            ideal = data["ideal_end"][take]
            truth = data["t90"][take]
            observed = measured < 0.02
            target = ideal < 0.02
            delta = measured - ideal
            row = {
                "camara": camera,
                "grupo": name,
                "tomas": len(ideal),
                "mediaIdeal": ideal.mean(),
                "media660": measured.mean(),
                "sesgo660": delta.mean(),
                "mae660": abs(delta).mean(),
                "p90Abs660": np.quantile(abs(delta), 0.9),
                "maeParche": abs(data["patch_end"][take] - ideal).mean(),
                "pasanIdeal": target.sum(),
                "pasan660": observed.sum(),
                "soloIdeal": (target & ~observed).sum(),
                "solo660": (observed & ~target).sum(),
            }
            for field, tag in (
                ("ideal", "Ideal"),
                ("patch", "Parche"),
                ("hybrid", "660"),
                ("weighted", "IdealPonderado"),
                ("equal", "IdealUniforme"),
                ("both", "IdealConsenso"),
            ):
                time = data[field + "_time"][take]
                emit = (time > 0) & (time <= 8)
                err = abs(time - truth)
                dated = emit & np.isfinite(truth)
                row["cruces" + tag] = emit.sum()
                row["aciertos" + tag] = (
                    (dated & (err < 0.5)).sum() if np.isfinite(truth).any() else None
                )
                row["maeTiempo" + tag] = err[dated].mean() if dated.any() else None
            yield row


def main():
    parts = [d for split in (*bank.EXAM, *bank.CONFIRM) for d in read(split)]
    data = {k: np.concatenate([part[k] for part in parts]) for k in parts[0]}
    rows = list(stats(data))
    if rows[0]["tomas"] != 73728:
        raise ValueError("Banco incompleto")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with DEST.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
