"""Percepción 446. El piloto personal se evalúa localmente, fuera del repositorio."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

import percepcion446


def evaluate(bank, tag, selected=None):
    from datos402 import expand, observations

    rows = bank.read(tag)
    obs = bank.profiles(tag)
    x = expand(observations(obs, bank.inputs(tag)), obs)
    if len(rows) != len(x):
        raise ValueError("Perfiles y películas no coinciden")
    ids = [i for i, r in enumerate(rows) if selected is None or r["key"] in selected]
    # La inferencia solo recibe los perfiles. Se adjuntan referencias después.
    preds = percepcion446.predict(x[ids])
    return [(rows[i], p) for i, p in zip(ids, preds, strict=True)]


def metrics(pairs, *, zero_abstains=True):
    error = [
        a - b
        for a, b in pairs
        if a is not None and b is not None and (not zero_abstains or a != 0)
    ]
    return {
        "n": len(pairs),
        "compared": len(error),
        "abstained": len(pairs) - len(error),
        "mae": float(np.mean(np.abs(error))) if error else None,
        "bias": float(np.mean(error)) if error else None,
        "within_half_second": sum(bool(abs(d) < 0.5 - 1e-9) for d in error),
    }


def pilot(path):
    import banco436

    with path.open(encoding="utf-8-sig") as f:
        table = list(csv.DictReader(f, delimiter=";"))
    indexed = {r["id_sintetico"]: r for r in table}
    if len(table) != 12 or len(indexed) != 12:
        raise ValueError("Se requieren las 12 películas únicas del piloto 441")
    result = {}
    for tag in banco436.GROUPS:
        for r, pred in evaluate(banco436, tag, indexed):
            item = indexed[r["key"]]
            value = item["respuesta_s"]
            t = item["T90_s"]
            response = (
                None
                if value in ("duda", "sin asignar")
                else float(value.replace(",", "."))
            )
            if (not t) != (r["T"] is None) or (
                t and abs(float(t.replace(",", ".")) - r["T"]) > 1e-5
            ):
                raise ValueError("Referencia inconsistente")
            result[r["key"]] = {
                "trial": item["toma_posible"],
                "response": response,
                "T90": r["T"],
                "unassigned": value == "sin asignar",
                "estimate": pred,
                "neighbor": item["efecto_vecino"] == "sí",
            }
    rows = [result[r["id_sintetico"]] for r in table]
    valid = [r for r in rows if r["response"] is not None and r["T90"] is not None]
    if len(valid) != 8 or sum(r["unassigned"] for r in rows) != 2:
        raise ValueError("Las respuestas no corresponden al primer piloto")
    common = [r for r in valid if r["estimate"]["time"] > 0]
    return {
        "note": "Comparación exploratoria de duraciones declaradas de una persona. "
        "El orden de 3 y 6 es desconocido. La estimación visual no confirma T90.",
        "visual_vs_reported": metrics(
            [(r["estimate"]["time"], r["response"]) for r in valid]
        ),
        "T90_vs_reported": metrics([(r["T90"], r["response"]) for r in valid]),
        "T90_vs_reported_common": metrics([(r["T90"], r["response"]) for r in common]),
        "rows": rows,
    }


def score_session(table, predictions):
    """Empareja el CSV del piloto nuevo sin promediar repeticiones ni retos."""

    def value(s):
        if not s:
            return None
        f = float(s.replace(",", "."))
        if not np.isfinite(f):
            raise ValueError("Tiempo no finito")
        return f

    output = []
    seen = set()
    for a in table:
        row, pred = predictions[a["id_sintetico"]]
        condition = (
            "vecino"
            if row["neighbor"]
            else "repetición"
            if row["pair"] in seen
            else "principal"
        )
        if (
            a["grupo"] != condition
            or a["par"] != row["pair"]
            or a["caso"] != row["case"]
            or (row["neighbor"] and row["pair"] not in seen)
            or abs(value(a["retirada_s"]) - row["start"]) > 1e-5
        ):
            raise ValueError("Identidad, condición o inicio incorrectos")
        seen.add(row["pair"])
        response = value(a["estimacion_s"])
        if (response is not None) != (a["respuesta"] == "cifra") or (
            response is not None and response <= 0
        ):
            raise ValueError("Respuesta incoherente")
        last = value(a["fin_menos_retirada_s"]) if response is not None else None
        # Comparar pulsaciones absolutas en el mismo origen de la película.
        # La referencia de retirada solo interviene en esta auditoría.
        corrected = (
            (pred["time"] + row["m"]["start"] - row["start"]) if pred["time"] else None
        )
        output.append(
            {
                "trial": a["toma"],
                "group": condition,
                "mode": a["metodo"],
                "case": row["case"],
                "kind": a["respuesta"],
                "reported": response,
                "stop_from_release": last,
                "T90": row["T"],
                "visual_duration": pred["time"] or None,
                "visual_stop_from_release": corrected,
            }
        )

    def group(name):
        rows = [r for r in output if r["group"] == name]
        matched = [
            r for r in rows if r["reported"] is not None and r["T90"] is not None
        ]
        common = [r for r in matched if r["visual_duration"] is not None]
        marked = [r for r in common if r["stop_from_release"] is not None]
        return {
            "n": len(rows),
            "reported_vs_visual": metrics(
                [(r["visual_duration"], r["reported"]) for r in matched]
            ),
            "reported_vs_T90_common": metrics(
                [(r["T90"], r["reported"]) for r in common]
            ),
            "stop_vs_visual_common": metrics(
                [
                    (r["visual_stop_from_release"], r["stop_from_release"])
                    for r in marked
                ],
                zero_abstains=False,
            ),
            "stop_vs_T90_common": metrics(
                [(r["T90"], r["stop_from_release"]) for r in marked]
            ),
        }

    return {
        "rows": output,
        "groups": {k: group(k) for k in ("principal", "repetición", "vecino")},
    }


def session(path):
    import banco444

    with path.open(encoding="utf-8-sig") as f:
        table = list(csv.DictReader(f, delimiter=";"))
    keys = {a["id_sintetico"] for a in table}
    if len(keys) != 18 or Counter(a["grupo"] for a in table) != {
        "principal": 12,
        "repetición": 2,
        "vecino": 6,
    }:
        raise ValueError("Se requiere una sesión completa de 447")
    scores = {r["key"]: (r, p) for r, p in evaluate(banco444, "desarrollo", keys)}
    if keys != scores.keys():
        raise ValueError("Las tomas no pertenecen al desarrollo de 444")
    return score_session(table, scores)


def report(records):
    def group(items):
        times = [(p["time"], r["T"]) for r, p in items if r["T"] is not None]
        controls = {}
        for case in ("detenida", "nula"):
            c = [p for r, p in items if r["case"] == case]
            controls[case] = {
                "n": len(c),
                "apparent_end": sum(p["time"] > 0 for p in c),
            }
        return {
            "n": len(items),
            "vs_T90": metrics(times),
            "controls": controls,
            "reasons": dict(Counter(p["reason"] for _, p in items)),
        }

    paired = {}
    for r, p in records:
        pair = paired.setdefault(r["pair"], {})
        if r["neighbor"] in pair:
            raise ValueError("Duplicado en condición del vecino")
        pair[r["neighbor"]] = (r, p)
    pairs = []
    for pair in paired.values():
        if set(pair) != {False, True}:
            raise ValueError("Par de escenas incompleto")
        a, b = pair[False], pair[True]
        if any(a[0][k] != b[0][k] for k in ("seed", "case", "T", "start")):
            raise ValueError("El par no corresponde a la misma escena")
        pairs.append((a[1]["time"], b[1]["time"]))
    return {
        "primary": group([(r, p) for r, p in records if not r["neighbor"]]),
        "challenge": group([(r, p) for r, p in records if r["neighbor"]]),
        "paired": {
            "n": len(pairs),
            "added": sum(not a and bool(b) for a, b in pairs),
            "lost": sum(bool(a) and not b for a, b in pairs),
            "shift_visible_both": metrics([(b, a) for a, b in pairs if a and b]),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--piloto", type=Path)
    mode.add_argument("--sesion", type=Path)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    if args.sesion:
        outcome = session(args.sesion)
        target = args.salida or args.sesion.with_suffix(".446.json")
    elif args.piloto:
        outcome = pilot(args.piloto)
        target = args.salida or args.piloto.with_name("Percepcion446.json")
    else:
        import banco444

        outcome = {tag: report(evaluate(banco444, tag)) for tag in banco444.GROUPS}
        target = args.salida or Path(__file__).with_name("Resultados446.json")
    target.write_text(
        json.dumps(outcome, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    print(target)
