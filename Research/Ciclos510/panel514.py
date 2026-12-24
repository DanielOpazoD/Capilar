"""Crear un informe portátil sin dependencias de red."""

import json
from rutas514 import HERE
from auditoriaFinal514 import change
from metricas514 import mark


def compact(r):
    local = r["local"]
    curve = local.get("curve") or []
    levels = [
        round(100 * (1 - v / local["gain"]), 3)
        if v is not None and local.get("gain")
        else None
        for v in curve
    ]

    def entry(k):
        p = r[k]
        v = mark(r, p)
        return dict(
            t=p and (p["t"] or "≥8"), ok=v["useful"], wrong=v["wrong"], fp=v["fp"]
        )

    z = r["first"]
    return dict(
        id=r["key"],
        hand=r["seed"],
        set=r["tag"],
        T=r["T"],
        case=r["case"],
        crf=r["crf"],
        limit=r["limit"],
        glove=r["glove"],
        motion=r["motion"],
        neighbor=r["neighbor"],
        a=entry("496"),
        b=entry("514"),
        change=change(r),
        why=r["reason514"],
        opt=z["reason"],
        local=levels,
        residual=local.get("observed8"),
        noise=z.get("noise"),
        event=r["seq"]["curve"]["event"],
        valid=r["valid"],
        side=r["seq"]["late"],
        arrived=r["seq"]["curve"]["arrived"],
        votes=r["seq"]["curve"]["late"],
        veto=r["review"]["reason"],
        confirmed=z["confirmed"],
        fixed=z["time"],
        family=r["family"],
        neuralTime=r["seq"]["point"],
        visibility=r["visible"],
        windows=z["curve"],
        tracked=r["tracked"],
    )


def secondary():
    study = json.loads((HERE / "Resultados514R.json").read_text())
    g = study["groups"]
    rows = []
    for title, group, val, den in [
        ("Respuestas", "total", "anyPositive", "positive"),
        ("Aciertos útiles", "total", "useful", "positive"),
        ("Aciertos entre las respuestas", "total", "useful", "anyPositive"),
        ("Aciertos entre 8 y 8,5 s", "objetivo", "useful", "positive"),
        ("Falsos positivos en controles", "total", "controlFP", "control"),
        ("Falsas prolongaciones", "total", "alarma", "eligible"),
        ("Cifras cortas en T90 ≥8 s", "total", "corta", "prolonged"),
    ]:
        values = [
            f"<td>{g[group][name][val]} / {g[group][name][den]}</td>"
            for name in ("496", "514R")
        ]
        rows.append("<tr><td>" + title + "</td>" + "".join(values) + "</tr>")
    status = "Cumple" if study["passed"] else "No cumple"
    return (
        "<table><tr><th>Indicador</th><th>496</th><th>514R</th></tr>"
        + "".join(rows)
        + '</table><p class="small">'
        + status
        + " todos los criterios técnicos de la réplica. El resultado principal de 514 se mantiene separado.</p>"
    )


def main():
    rows = list(
        map(json.loads, (HERE / "Evaluacion514.jsonl").read_text().splitlines())
    )
    data = [compact(r) for r in rows]
    data.sort(
        key=lambda r: (
            -int(r["b"]["ok"] > r["a"]["ok"]),
            r["T"] or 99,
            r["hand"],
            r["crf"],
        )
    )
    ref = json.loads((HERE / "Referencia514.json").read_text())
    html = (
        (HERE / "plantilla514.html")
        .read_text()
        .replace("__REF__", ref["reference"])
        .replace("__REPLICA__", secondary())
        .replace(
            "__DATA__",
            json.dumps(
                data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )
    (HERE / "Capilar514.html").write_text(html)


if __name__ == "__main__":
    main()
