"""Crear un informe portátil sin dependencias de red."""

import json
from rutas508 import HERE
from auditoriaFinal508 import change
from metricas508 import mark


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

    z = r["memory"]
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
        b=entry("508"),
        change=change(r),
        why=r["reason508"],
        opt=z["reason"],
        local=levels,
        residual=z.get("deficit8"),
        noise=z.get("noise"),
        event=r["seq"]["curve"]["event"],
        valid=r["valid"],
        side=r["seq"]["late"],
        arrived=r["seq"]["curve"]["arrived"],
        votes=r["seq"]["curve"]["late"],
        veto=r["brake"]["reason"],
        stable=z.get("stability"),
        windows=z.get("windows"),
        tracked=r["tracked"],
    )


def main():
    rows = list(
        map(json.loads, (HERE / "Evaluacion508.jsonl").read_text().splitlines())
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
    ref = json.loads((HERE / "Referencia508.json").read_text())
    html = (
        (HERE / "plantilla508.html")
        .read_text()
        .replace("__REF__", ref["reference"])
        .replace(
            "__DATA__",
            json.dumps(
                data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("<", "\\u003c"),
        )
    )
    (HERE / "Capilar508.html").write_text(html)


if __name__ == "__main__":
    main()
