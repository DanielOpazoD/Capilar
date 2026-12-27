"""Informe interactivo de la lectura retrospectiva con las tres distribuciones."""

import json
from rutas496 import HERE
from casos496 import alert
from metricas496 import band, mark

MODELS = ("478R", "484R", "489T", "490", "496T", "496", "centro")


def decision(r, k):
    a = mark(r, r[k])
    for code, name in (
        ("f", "fp"),
        ("w", "wrong"),
        ("l", "correctLong"),
        ("h", "hit"),
        ("m", "point"),
    ):
        if a[name]:
            return code
    return "a"


def series(rows):
    data = []
    counts = {}
    for r in rows:
        counts[r["sha"]] = counts.get(r["sha"], 0) + 1
    for r in rows:
        d = {
            k: r[k]
            for k in (
                "seed",
                "tag",
                "crf",
                "case",
                "T",
                "glove",
                "contrast",
                "motion",
                "neighbor",
                "limit",
            )
        }
        d.update(
            band=band(r),
            flag=alert(r) if r["496"] else None,
            residual=[r["stability"].get("end"), r["local"].get("end")],
            action=r["reason"],
            why=r["tissue"]["reason"],
            whyWindow=r["windows"]["reason"],
            at8=r["dual"]["at8"] if r["valid"] else None,
            duplicate=counts[r["sha"]] > 1,
            codes="".join(decision(r, k) for k in MODELS),
            values=[r[k]["t"] if r[k] else None for k in MODELS],
        )
        local = r["local"]
        w = r["windows"]
        gain = local.get("gain")
        if w["candidate"] is not None and gain:
            points = [
                None if x is None else round(100 * x / gain, 3) for x in local["curve"]
            ]
            d.update(
                points=points,
                candidate=w["candidate"],
                confirmed=w["confirmedAt"],
                checkpoints=[
                    dict(
                        delay=u["delay"],
                        reason=u["reason"],
                        ok=u["ok"],
                        through=u["through"],
                    )
                    for u in w["windows"]
                ],
                optical=w["reason"],
                outcome=r["reason"],
                risk=r["risk"],
                tissue=r["tissue"]["time"],
                offset=r["origin"] - r["start"],
            )
        data.append(d)
    return data


def build():
    rows = list(
        map(json.loads, (HERE / "Evaluacion496.jsonl").read_text().splitlines())
    )
    results = json.loads((HERE / "Resultados496.json").read_text())["conjunto"]
    bundle = dict(rows=series(rows), adopt=results["criteria"]["promote"])
    content = json.dumps(
        bundle, allow_nan=False, ensure_ascii=False, separators=(",", ":")
    )
    (HERE / "Capilar496.html").write_text(
        (HERE / "panel496.template").read_text().replace("__DATA__", content)
    )


if __name__ == "__main__":
    build()
