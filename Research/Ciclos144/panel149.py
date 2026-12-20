"""Laboratorio descriptivo posterior al examen. No infiere ni cambia decisiones."""

import json
import shutil
from pathlib import Path

import numpy as np

from bancos144 import CACHE, NEW, folder, names
from verificar149 import OUT, ROOT, read, score, stats, suffix

LABELS = {"149": "General", "estres": "Luz y movimiento", "deriva": "Deriva de color"}
READERS = {"base": "85", "last": "136", "reference": "142", "event": "148"}
# Cada pareja contiene dos tomas de una misma mano. Las etiquetas describen
# intervenciones de diseño y no presuponen el desenlace de ningún motor.
SCENES = {
    "149": [
        ("Cruce lento y detención", 2, 3, "hit"),
        ("Cambio de luz sobre el control", 3, 8, "gap"),
        ("Deriva sobre el control", 3, 9, "gap"),
        ("Rebote después del cruce", 2, 7, "switch"),
        ("Dos respuestas rápidas", 0, 6, "error"),
        ("Sin blanqueamiento y sin cruce", 4, 5, "gap"),
        ("Desacuerdo entre referencias", 2, 3, "gap"),
        ("Distancia al 90 %", 0, 1, "false"),
        ("Dos relojes sobre la misma mano", 2, 7, "gain"),
    ],
    "deriva": [
        ("Cruce con y sin deriva", 0, 2, "switch"),
        ("Control con y sin deriva", 1, 3, "false"),
        ("Desacuerdo de las referencias", 0, 2, "gap"),
    ],
    "estres": [
        ("Cruce bajo un foco móvil", 0, 2, "hit"),
        ("Mismo MP4, dos desenlaces", 0, 1, "identical"),
        ("Movimiento de cámara", 0, 4, "switch"),
        ("Foco móvil y cámara en movimiento", 0, 6, "gap"),
        ("Dos controles", 1, 7, "false"),
        ("Cruce lento y detención", 0, 1, "gain"),
    ],
}
SLOTS = {
    "149": [
        "Rápida",
        "Detención",
        "Larga",
        "Detención",
        "Sin blanqueamiento",
        "En curso",
        "Rebote",
        "Rebote",
        "Destello",
        "Deriva",
    ],
    "deriva": ["Original", "Control", "Con deriva", "Control con deriva"],
    "estres": [
        "Original",
        "Control",
        "Foco móvil",
        "Control y foco",
        "Movimiento",
        "Control y cámara",
        "Foco y cámara",
        "Control con ambos",
    ],
}


def rounded(array):
    return np.asarray(array, dtype=float).round(6).tolist()


def describe(row, reader):
    audit = score(row, row[reader])
    return {
        "value": audit["t"],
        "error": audit["error"],
        "state": (
            "silent"
            if not audit["emitted"]
            else "early"
            if audit["early"]
            else "false"
            if audit["fp"]
            else "hit"
            if audit["hit"]
            else "miss"
        ),
    }


def optical(bank, rows, k):
    tracked = [r for r in rows if r["idx"] is not None]
    assert [r["idx"] for r in tracked] == list(range(len(tracked)))
    with np.load(folder(k) / "146.npz", allow_pickle=False) as data:
        level, sigma = data["level"], data["sigma"]
    with np.load(CACHE / "luz" / (bank + ".npz"), allow_pickle=False) as truth:
        ix = {key: i for i, key in enumerate(truth["keys"])}
        ids = [ix[r["key"]] for r in tracked]
        assert truth["valid"][ids].all()
        target = truth["d"][ids]
    assert level.shape == sigma.shape == (len(tracked), 4, 38)
    assert target.shape == (len(tracked), 38)
    assert all(np.isfinite(a).all() for a in (level, sigma, target))
    return level, sigma, target


def rank(rows, preference, gap):
    old = [score(r, r["reference"]) for r in rows]
    new = [score(r, r["event"]) for r in rows]
    value = {
        "hit": sum(a["hit"] for a in new),
        "false": sum(a["fp"] for a in new),
        "gain": sum(a["hit"] and not b["hit"] for a, b in zip(new, old)),
        "gap": max(gap[r["idx"]] for r in rows),
        "switch": int(new[0]["emitted"] != new[1]["emitted"]),
        "error": max(a["error"] or 0.0 for a in new),
    }
    return value[preference], value["gain"], value["hit"], value["gap"]


def examples(bank, rows, level, sigma, target):
    hands = {}
    for r in rows:
        if r["idx"] is not None:
            hands.setdefault(r["seed"], {})[r["slot"]] = r
    gap = np.max(np.abs(level[:, 0, -16:] - level[:, 1, -16:]), axis=1)

    def pack(row, j, side):
        i, slot = row["idx"], row["slot"]
        src = CACHE / bank / row["arm"] / "clips" / (row["key"] + ".mp4")
        dest = OUT / f"{bank}-{j}-{side}.mp4"
        shutil.copyfile(src, dest)
        # No blanqueamiento en 4. El déficit nulo de almacenamiento no
        # representa una recuperación de 100 % ni define un cruce de T90.
        blank = bank == "149" and slot == 4
        return {
            "file": dest.relative_to(ROOT).as_posix(),
            "blank": blank,
            "name": SLOTS[bank][slot],
            "seed": row["seed"],
            "zero": row["start"],
            "shift": row["onset"] - row["start"],
            "glove": row["glove"],
            "camera": row.get("camera"),
            "target": None if blank else rounded(target[i]),
            "deficit": rounded(level[i]),
            "sigma": rounded(sigma[i]),
            "ref": row["T"],
            "reason": row["reason"],
            "margin": row["diagnostic"].get("margin"),
            "readings": [describe(row, key) for key in READERS],
        }

    result, used = [], set()
    for j, (name, first, second, preference) in enumerate(SCENES[bank]):
        if preference == "identical":
            twin = json.loads((ROOT / "simulador/IntegridadGlobal.json").read_text())[
                "byteIdenticalPairs"
            ][0]
            pair = [hands[twin["seed"]][slot] for slot in twin["slots"]]
            clips = [pack(r, j, side) for side, r in enumerate(pair)]
            assert (ROOT / clips[0]["file"]).read_bytes() == (
                ROOT / clips[1]["file"]
            ).read_bytes()
            assert clips[0]["deficit"] == clips[1]["deficit"]
            result.append({"name": name, "clips": clips})
            continue
        choices = []
        for seed, hand in sorted(hands.items()):
            a, b = first, second
            # Si hay una emisión falsa, presentar su propio gemelo disponible.
            if preference == "false":
                faults = [m for m, r in hand.items() if score(r, r["event"])["fp"]]
                if faults:
                    b = faults[0]
                    a = (2 if b in (3, 5, 7, 8, 9) else 0) if bank == "149" else b ^ 1
                    if a == b:
                        a = 1 if b == 0 else 3
            if a not in hand or b not in hand:
                continue
            pair = [hand[a], hand[b]]
            slow = 6 <= (pair[0]["T"] or 0) < 8
            pref = rank(pair, preference, gap)
            quality = (
                pref[0] if preference == "false" else 0,
                slow if bank == "149" and j in (0, 3, 8) else True,
                (seed, a, b) not in used,
                pref,
                -seed,
            )
            choices.append((quality, pair))
        _, pair = max(choices, key=lambda item: item[0])
        used.add((pair[0]["seed"], pair[0]["slot"], pair[1]["slot"]))
        if preference == "false" and any(score(r, r["event"])["fp"] for r in pair):
            name = "Un falso positivo del 148"
        result.append(
            {"name": name, "clips": [pack(r, j, side) for side, r in enumerate(pair)]}
        )
    return result


def metrics(rr):
    columns = ("valid", "positive", "hit", "large", "mae", "controls", "fp")
    return [
        {k: v for k, v in stats(rr, key).items() if k in columns} for key in READERS
    ]


def report_for(k):
    bank = names[k]
    tag = suffix[bank]
    rows = read(f"Lecturas{tag}.json")
    level, sigma, target = optical(bank, rows, k)
    bands = {
        "all": rows,
        "slow": [r for r in rows if 6 <= (r["T"] or 0) < 8],
        "tail": [r for r in rows if (r["T"] or 0) >= 8],
    }
    bins = [
        metrics([r for r in rows if lo <= (r["T"] or 0) < lo + 0.5])
        for lo in (6, 6.5, 7, 7.5)
    ]
    # MAE en una ventana fija, sin condicionar a la admisión o al instante de cruce.
    groups = {}
    for label, group in (
        ("all", rows),
        ("slow", bands["slow"]),
        ("controls", [r for r in rows if r["T"] is None]),
    ):
        ids = [
            r["idx"]
            for r in group
            if r["idx"] is not None and not (bank == "149" and r["slot"] == 4)
        ]
        if ids:
            errors = np.abs(level[ids, :, -3:] - target[ids, None, -3:])
            groups[label] = {
                "n": len(ids),
                "mae": rounded(errors.mean((0, 2))),
                "uncertainty": rounded(sigma[ids, :, -3:].mean((0, 2))),
                "gap": float(abs(level[ids, 0, -3:] - level[ids, 1, -3:]).mean()),
            }
    faults = {
        key: {r["key"] for r in rows if score(r, r[key])["fp"]} for key in READERS
    }
    return {
        "bank": bank,
        "label": LABELS[bank],
        "bands": {g: metrics(v) for g, v in bands.items()},
        "bins": bins,
        "groups": groups,
        "scenes": examples(bank, rows, level, sigma, target),
        "n": len(rows),
        "hands": len({r["seed"] for r in rows}),
        "missing": sum(r["idx"] is None for r in rows),
        "new": [len(faults["event"] - faults[m]) for m in READERS if m != "event"],
        "csv": f"r149/Lecturas{tag}.csv",
    }


def main():
    tests = {names[k]: report_for(k) for k in NEW}
    validation = json.loads((ROOT / "r148r/Lecturas.json").read_text())
    rescues = []
    for r in validation:
        if r["extra"] and not r["event"]:
            src = CACHE / "replica/estres/reto/clips" / (r["key"] + ".mp4")
            dest = ROOT / "r148r" / f"adicional-{len(rescues) + 1}.mp4"
            shutil.copyfile(src, dest)
            rescues.append(
                dict(
                    path=dest.relative_to(ROOT).as_posix(),
                    hand=r["seed"],
                    slot=r["slot"],
                    truth=r["T"],
                    t=r["extra"]["t90"],
                    start=r["start"],
                )
            )
    assert len(rescues) == 8
    data = {
        "rescues": rescues,
        "tests": [tests[b] for b in ("estres", "149", "deriva")],
        "readers": list(READERS.values()),
    }
    html = (Path(__file__).parent / "plantilla.html").read_text()
    encoded = json.dumps(
        data, allow_nan=False, ensure_ascii=False, separators=(",", ":")
    )
    (ROOT / "Panel.html").write_text(
        html.replace("__DATA__", encoded.replace("<", "\\u003c"))
    )


if __name__ == "__main__":
    main()
