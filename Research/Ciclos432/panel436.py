"""Laboratorio retrospectivo autónomo de Capilar 436."""

import csv
import json
import math
from pathlib import Path

from metricas436 import mark

HERE = Path(__file__).resolve().parent
READERS = (
    "anterior",
    "prev424",
    "prev430",
    "final",
    "tabular",
    "temporal",
    "regional",
    "pareado",
    "sinArea",
    "sinReloj",
    "prev418",
    "prev412",
    "referencia",
    "base",
    "principal",
    "revisada",
    "previa",
    "v388",
    "ultima",
    "prev406",
)


def number(raw):
    if raw in (None, ""):
        return None
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("Valor no finito")
    return value


def prepare(row, curve):
    item = {
        k: row[k]
        for k in ("key", "seed", "tag", "family", "light", "crf", "case", "decision")
    }
    for k in ("glove", "motion", "valid"):
        item[k] = row[k] in ("1", "1.0", "True")
    for k in ("limit", "T", "contrast"):
        item[k] = number(row[k])
    item["models"] = []
    for k in READERS:
        m = mark(row, k)
        item["models"].append(
            {
                **{s: v for s, v in m.items() if v or s == "error"},
                "side": number(row[k + "_side"]),
                "t": number(row[k + "_t"]),
            }
        )
    signals = {}
    if item["valid"]:
        item["delta"] = number(row["origin"]) - number(row["start"])
        item["rival"] = number(row["rival"])
        if item["rival"] is None or not 0 <= item["rival"] <= 1:
            raise ValueError("Falta la probabilidad rival de 411")
        item["loss417"] = number(row["loss417"])
        if item["loss417"] is None or not 0 <= item["loss417"] <= 1:
            raise ValueError("Falta el riesgo de pérdida óptica de 417")
        for k in (
            "median430",
            "event430",
            "joint432",
            "cross432",
            "late432",
            "area433",
            "peak433",
            "cross433",
            "lost434",
            "time435",
            "late435",
            "median424",
            "event424",
            "cross429",
            "fijo426",
            "conjunto_median",
            "conjunto_anchored",
            "shared423",
            "conjunto_zoneVote",
        ):
            item[k] = number(row[k])
            if item[k] is None:
                raise ValueError(f"Falta {k} en un perfil válido")
        for k in (
            "event430",
            "joint432",
            "cross432",
            "late432",
            "area433",
            "peak433",
            "cross433",
            "lost434",
            "late435",
        ):
            if not 0 <= item[k] <= 1:
                raise ValueError(f"Puntuación fuera de rango en {k}")
        item["zones"] = [number(v) for v in curve["zones"]]
        if len(item["zones"]) != 13 or not all(0 <= v <= 1 for v in item["zones"]):
            raise ValueError("Votos zonales inválidos")
        if not math.isclose(
            sum(item["zones"]) / 13, item["conjunto_zoneVote"], abs_tol=1e-5
        ):
            raise ValueError("Votos y media no coinciden")
        if not 0 <= item["shared423"] <= 1:
            raise ValueError("Puntuación 423 inválida")
        for k in ("prior", "multi", "trace", "fit"):
            signals[k] = [round(100 * v, 4) for v in curve[k]]
        signals["gapTrace"] = [round(v, 4) for v in curve["gapTrace"]]
    if row["case"] != "nula":
        signals["target"] = [round(100 * v, 4) for v in curve["target"]]
    if any(len(v) != 38 for v in signals.values()):
        raise ValueError("Cada trayectoria requiere 38 ventanas")
    item["curves"] = signals
    return item


def main(folder=HERE):
    folder = Path(folder)
    with (folder / "Evaluacion436.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    curves = json.loads((folder / "Curvas436.json").read_text())
    results = json.loads((folder / "Resultados436.json").read_text())
    if not rows or len(curves) != len(rows) or set(curves) != {r["key"] for r in rows}:
        raise ValueError("No coinciden perfiles y evaluación")
    cases = [prepare(row, curves[row["key"]]) for row in rows]
    # La auditoría opcional de pares es posterior a la predicción individual.
    pixels = folder / "Pixeles436b.json"
    if pixels.exists():
        index = {item["key"]: item for item in cases}
        for pair in json.loads(pixels.read_text())["pairs"]:
            a, b = index[pair["key"]], index[pair["control"]]
            if (a["case"], b["case"]) != ("llega", "detenida") or any(
                a[k] != b[k] for k in ("seed", "crf", "motion", "light", "family")
            ):
                raise ValueError("Gemelos incompatibles")
            for item in (a, b):
                if "same" in item or not isinstance(pair["sameThroughT90"], bool):
                    raise ValueError("Etiqueta de pérdida mal definida")
                item["same"] = pair["sameThroughT90"]
                if "afterT90" in pair:
                    frames = pair["afterT90"]["frames"]
                    if type(frames) is not int or not 0 <= frames <= 15:
                        raise ValueError("Ventana de diferencias inválida")
                    item["sameAfter"] = frames == 0
        if any(("same" in item) != (item["case"] != "nula") for item in cases):
            raise ValueError("Auditoría de gemelos incompleta")
    for i, k in enumerate(READERS):
        for f in ("joint", "valid", "fp", "early", "useful", "under", "over", "long"):
            if (
                sum(r["models"][i].get(f, 0) for r in cases)
                != results["both"]["all"][k][f]
            ):
                raise ValueError(f"Discrepancia en el lector {k}, campo {f}")
    paired = {}
    for i, item in enumerate(cases):
        if item["case"] != "llega":
            continue
        key = tuple(item[k] for k in ("seed", "family", "light", "motion"))
        if item["crf"] in paired.setdefault(key, {}):
            raise ValueError("Compresión repetida para la misma escena")
        paired[key][item["crf"]] = i
    if any(
        set(pair) != {"18", "28"} or cases[pair["18"]]["T"] != cases[pair["28"]]["T"]
        for pair in paired.values()
    ):
        raise ValueError("Faltan pares de compresión con el mismo T90")
    gate = results["gate"]
    if (
        type(gate["promote"]) is not bool
        or all(gate["criteria"].values()) != gate["promote"]
    ):
        raise ValueError("Decisión inconsistente")
    payload = {
        "coding": list(paired.values()),
        "rows": cases,
        "gate": gate,
    }
    text = (
        (HERE / "informe436.html.in")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )
    (folder / "Capilar436.html").write_text(text)


if __name__ == "__main__":
    main()
