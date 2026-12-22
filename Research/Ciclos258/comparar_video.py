"""Compara en memoria los lectores y el anexo de acuerdo. No elige según la respuesta."""

import argparse
from pathlib import Path
from acuerdo263 import intersect


def compare_video(path):
    from lector262 import analyze
    from anatomia222 import c

    times, _ = c.atlas80.decode(path)
    if not len(times) or times[-1] < 9.9:
        return "Sin cifra · Faltan 9,9 s de observación tras la retirada"
    result = analyze(path)
    extra = intersect(result.get("256"), result.get("262"))

    def label(event):
        if event is None:
            return "sin cifra"
        if event["t90"] >= 8:
            return "≥8 s"
        return f"{event['t90']:.2f} s".replace(".", ",")

    lines = ["Investigación · Sin validación clínica"]
    for k in ("244", "256", "262"):
        lines.append(f"{k} · {label(result.get(k))}")
    lines.append(f"Acuerdo exploratorio 256 y 262 · {label(extra)}")
    lines.append(f"Decisión 262 · {result['via']}")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    try:
        print(compare_video(args.video))
    except (ValueError, FileNotFoundError) as e:
        parser.exit(2, f"Sin cifra · {e}\n")
