"""Panel autocontenido. Exportar únicamente trayectorias y resultados simulados."""

import json
from comparar287 import groups
from metricas287 import read, ROOT, compare


def build():
    exam, confirm, old, _ = groups()
    result = read(ROOT / "Resultado.json")
    info = read(ROOT / "Informe287.json")
    sig = read(ROOT / "Referencia287.json")

    def record(r, bank):
        key = r["key"]
        err, fp = compare(r, "286")
        return dict(
            bank=bank,
            hand=r["seed"],
            trial=r["bank"],
            slot=r["slot"],
            actual=r["T"],
            via=r["via"],
            offset=r.get("origin", r["start"]) - r["start"],
            t=r["286"],
            prior=r["244"],
            prev=r["280"],
            extra=bool(r["286"] and not r["244"]),
            fp=bool(fp),
            wrong=bool(err >= 0.5),
            curves=dict(real=sig[key], **r.get("curves", {})),
        )

    cases = [
        record(r, j)
        for j, rows in enumerate((exam, confirm))
        for r in rows
        if r["T"] is None or 6 <= r["T"] < 8
    ]
    assert len(cases) == 1920
    cases.sort(
        key=lambda v: (
            not v["fp"],
            not v["extra"],
            not v["wrong"],
            v["t"] is None,
            v["bank"],
            v["hand"],
            v["slot"] or 0,
        )
    )
    data = dict(
        sets=result["sets"],
        info=info,
        history=read(ROOT / "Centinela287.json"),
        cases=cases,
        negatives={k: len(a) for k, a in info["negative"].items()},
    )
    html = (
        (ROOT / "panel.in")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                data, separators=(",", ":"), ensure_ascii=False, allow_nan=False
            ).replace("</", "<\\/"),
        )
    )
    (ROOT / "Panel.html").write_text(html)
    print("Panel", len(html))


if __name__ == "__main__":
    build()
