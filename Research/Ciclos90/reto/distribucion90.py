"""Compara variables de diseño por mano. Solo abre índices sintéticos y sus sellos."""

import json
import statistics as stats
from collections import Counter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "build" / "ciclos90"


def get(group, n):
    folder = ROOT / group
    stamp = json.loads((folder / "ready.json").read_text())
    raw = (folder / "reto.json").read_bytes()
    if sha256(raw).hexdigest() != stamp["sha256"]["reto.json"]:
        raise ValueError("Índice modificado")
    rows = json.loads(raw)
    if len(rows) != n * 8 or len({r["seed"] for r in rows}) != n:
        raise ValueError("Tamaño incorrecto")
    out = []
    for i in range(0, len(rows), 8):
        block = rows[i : i + 8]
        if [r["index82"] for r in block] != list(range(8)) or len(
            {r["seed"] for r in block}
        ) != 1:
            raise ValueError("Mano incompleta")
        pos, neg = block[:2]
        out.append(
            dict(
                **{
                    k: pos[k]
                    for k in (
                        "seed",
                        "T",
                        "law",
                        "pressure",
                        "release",
                        "glove",
                        "fingers",
                        "crf",
                        "camera81",
                        "tissue81",
                        "exposure81",
                    )
                },
                stop=neg["mode"],
                limit=neg["ceiling"],
                **pos["schedule90"],
            )
        )
    return out


def compare(a, b):
    fields = (
        "T",
        "limit",
        "release",
        "lightPeriod",
        "power",
        "motionPeriod",
        "drift",
        "roll",
        "zoom",
    )
    classes = (
        "glove",
        "camera81",
        "law",
        "stop",
        "fingers",
        "pressure",
        "tissue81",
        "exposure81",
        "crf",
    )
    out = {}
    for key in fields:
        x = [r[key] for r in a]
        y = [r[key] for r in b]
        denom = ((stats.variance(x) + stats.variance(y)) * 0.5) ** 0.5
        out[key] = dict(
            medianas=[stats.median(x), stats.median(y)],
            medias=[stats.mean(x), stats.mean(y)],
            diferenciaEstandarizada=(stats.mean(y) - stats.mean(x)) / denom
            if denom
            else None,
        )
    for key in classes:
        out[key] = [dict(Counter(str(r[key]) for r in bank)) for bank in (a, b)]
    return out


if __name__ == "__main__":
    a = get("estres", 48)
    b = get("simetrico", 96)
    if {r["seed"] for r in a} & {r["seed"] for r in b}:
        raise ValueError("Manos compartidas")
    print(
        json.dumps(
            {"orden": ["estres", "simetrico"], "datos": compare(a, b)},
            indent=1,
            allow_nan=False,
        )
    )
