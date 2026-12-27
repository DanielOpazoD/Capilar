"""Seguridad por mano y separación entre verificación de cruce y estimación de tiempo."""

from comparar281 import groups
from metricas281 import ROOT, KEYS, read, report, compare, matched
from collections import Counter
import csv, json, math


def pairs(rows, manifest):
    lookup = {(r["bank"], r["seed"], r["slot"]): r for r in rows}
    with (ROOT / "banco" / manifest).open() as f:
        for v in csv.DictReader(f):
            a, b = [
                lookup[v["group"], int(v["seed"]), int(v[i])]
                for i in ["slot", "control"]
            ]
            assert b["T"] is None and abs(a["T"] - float(v["t90"])) < 1e-6
            yield a, b, v


def one(sample):
    pts = [(a, b) for a, b, v in sample if "scores" in a and "scores" in b]

    def channel(j):
        data = [(a["scores"][j], b["scores"][j]) for a, b in pts]
        return dict(
            order=sum(1 if a > b else 0.5 if a == b else 0 for a, b in data),
            margin=sum(a - b for a, b in data) / len(data) if data else None,
            high=sum(a > 0.9 for a, b in data),
            falseHigh=sum(b > 0.9 for a, b in data),
        )

    return dict(
        n=len(sample),
        complete=len(pts),
        hands=len({a["seed"] for a, b, v in sample}),
        readings={s: channel(i) for i, s in enumerate(["270", "276", "marcador"])},
        byModel={
            k: dict(
                solved=sum(
                    int(compare(a, k)[0] < 0.5 and not b[k]) for a, b, v in sample
                ),
                false=sum(bool(b[k]) for a, b, v in sample),
                valid=report([a for a, b, v in sample], k)["valid"],
            )
            for k in KEYS
        },
    )


def controls(rows):
    c = {v["seed"] for v in rows if v["T"] is None}
    out = {"n": len(c)}
    for k in KEYS:
        false = {v["seed"] for v in rows if v["T"] is None and v[k]}
        out[k] = dict(
            n=len(false),
            upperIfZero=1 - 0.05 ** (1 / len(c)) if not false and c else None,
        )
    return out


def diagnose(rows):
    missed = [v for v in rows if 6 <= (v["T"] or 0) < 8 and not v["280"]]
    before = [v for v in rows if not v["244"] and v["280"]]
    errors = [v for v in rows if v["280"] and compare(v, "280")[0] >= 0.50]
    fp = [v for v in rows if compare(v, "280")[1]]
    assert all(v["280"] for v in rows if v["244"])

    def group(data):
        return {m: report(data, m) for m in ["244", "264", "280"]}

    # Aislar el cambio del reloj en lecturas antiguas frente a agregar cifras nuevas.
    slow = [v for v in rows if 6 <= (v["T"] or 0) < 8]
    same = [v for v in slow if v["244"]]
    for r in same:
        assert r["280"] and r["244"]["at"] == r["280"]["at"]
    win = sum(int(compare(r, "280")[0] < 0.50 <= compare(r, "244")[0]) for r in same)
    loss = sum(int(compare(r, "244")[0] < 0.50 <= compare(r, "280")[0]) for r in same)
    veto = [r for r in rows if r["274"] and not r["280"]]
    return dict(
        controls=controls(rows),
        first=dict(Counter(v["via"] for v in missed)),
        extra=report(before, "280"),
        newHands=len({r["seed"] for r in before}),
        common=group(same),
        clockWin=win,
        clockLoss=loss,
        blocked274=report(veto, "274"),
        earlyFP=sum(r["T"] is not None for r in fp),
        errorEarly=sum(r["280"]["t90"] < r["T"] for r in errors),
        errorLate=sum(r["280"]["t90"] >= r["T"] for r in errors),
        slow=matched(slow, "244"),
        special=group([r for r in slow if r["T"] >= 7.5]),
    )


def contrast():
    m, e, old, _ = groups()
    result = {}
    fields = [
        "banco",
        "clave",
        "mano",
        "T90_programado_s",
        "T90_280_s",
        "error_s",
        "FP",
        "256",
        "262",
        "264",
        "P_276",
        "P_marcador_final",
        "residuo",
        "dispersion",
    ]
    with (ROOT / "Adicionales.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields)
        for name, rows in [("examen", m), ("confirmación", e), ("archivo", old)]:
            result[name] = diagnose(rows)
            for r in rows:
                if r["244"] or not r["280"]:
                    continue
                x = r["scores"]
                err, fp = compare(r, "280")
                writer.writerow(
                    [
                        name,
                        r["key"],
                        r["seed"],
                        r["T"],
                        r["280"]["t90"],
                        err if math.isfinite(err) else None,
                        int(fp),
                        *[int(bool(r[k])) for k in ["256", "262", "264"]],
                        x[1],
                        x[2],
                        x[11],
                        x[12],
                    ]
                )
    for name, rows, file in [
        ("examen", m, "Gemelos281.csv"),
        ("confirmación", e, "GemelosConfirmacion.csv"),
    ]:
        pairs0 = list(pairs(rows, file))
        slow = [t for t in pairs0 if 6 <= t[0]["T"] < 8]
        sets = dict(
            all=pairs0,
            slow=slow,
            near=[t for t in slow if float(t[2]["maxOnGrid"]) >= 0.89],
            slowGlove=[t for t in slow if t[2]["gloved"].lower() == "true"],
            slowBare=[t for t in slow if t[2]["gloved"].lower() == "false"],
        )
        result[name]["pairs"] = {k: one(lst) for k, lst in sets.items()}
    path = ROOT / "Contrastes.json"
    if not path.exists():
        path.write_text(
            json.dumps(result, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(path) == result
    print("Comparaciones por mano y por pareja verificadas")


if __name__ == "__main__":
    contrast()
