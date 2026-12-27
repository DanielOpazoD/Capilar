"""Generar el panel y cotejar las admisiones al releer los originales."""

import json
from comparar239 import group, series, ROOT


def verify():
    data = group("Resultado")
    rows, h, full = series()
    delta = group("Relectura")
    assert len({r["key"] for r in delta}) == len(delta)
    assert max(r["delta"] for r in delta) < 0.001
    reviewed = {r["key"] for r in delta}
    for r in rows:
        if any(bool(r[k]) != bool(r["238"]) for k in ("220", "232")) or (
            r["238"] and (r["T"] is None or abs(r["T"] - r["238"]["t90"]) >= 0.5)
        ):
            assert r["key"] in reviewed
    for k in ("220", "232"):
        assert (
            data["sets"]["total"][k]["valid"]
            == data["paired"][k]["total"]["lost"]["valid"]
            + data["paired"][k]["total"]["prior"]["valid"]
        )
    assert (
        sum(z["valid"] for z in data["waits"].values())
        == data["sets"]["total"]["238"]["valid"]
    )
    return {
        k: data[k]
        for k in ("sets", "fixed", "promote", "newFalse", "bayes", "waits", "missing")
    }


if __name__ == "__main__":
    payload = verify()
    payload["extra"] = group("Concordancia")["groups"]["extra"]
    text = (
        (ROOT / "Panel.in.html")
        .read_text()
        .replace(
            "@@DATA@@",
            json.dumps(
                payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ),
        )
    )
    out = ROOT / "Panel.html"
    if not out.exists():
        out.write_text(text)
    assert out.read_text() == text
    print("Panel y relecturas verificados")
