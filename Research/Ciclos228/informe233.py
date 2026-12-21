"""Auditoría secundaria de la revisión temporal y el contraste físico."""

from comparar233 import series, read, ROOT, group, report, matched, compare, compact
from puente import bridge, SEEDS, digest
import json


def study():
    for k, v in group("SelloPuente").items():
        assert digest(ROOT / k) == v
    rows, h, full = series()
    lookup = {(r["series"], r["key"]): r["raw"] for r in group("OpticaAnterior")}
    labels = group("Etiquetas")
    for k, rr in h.items():
        for r in rr:
            if r["226"] and not r["220"]:
                r["raw"] = lookup.pop((k, r["key"]))
    assert not lookup
    for r in rows:
        r["raw"] = r.get("checks232", [None])[0]
    for r in full:
        r["puente"] = bridge(r)
        r["fecha"] = (r["226"] or r["220"]) if r["220"] else None
        if r["220"]:
            assert all(r["232"][key] == r["220"][key] for key in ("at", "onset"))
            assert abs(r["232"]["t90"] - r["fecha"]["t90"]) < 1e-6
    extra = group("ExtraLotes")
    assert (
        len(extra)
        == len({r["sha"] for r in extra})
        == len({r["key"] for r in extra})
        == 576
    )
    assert set(SEEDS) == {r["seed"] for r in extra}
    for k in ("seed", "key", "sha"):
        assert {r[k] for r in extra}.isdisjoint(r.get(k) for r in full)
    for r in extra:
        assert bridge(r) == r["puente"]
    z = {}
    for k, part in [("examen", rows), ("archivo", full), ("adicional", extra)]:
        a = compact(part)
        if k != "adicional":
            a["fecha"] = report(part, "fecha")
        a["puente"] = report(part, "puente")
        for key in ["232", "puente"]:
            a["nuevos" + key] = [
                r["key"]
                for r in part
                if compare(r, key)[1] and not compare(r, "220")[1]
            ]
            a["altas" + key] = matched(part, "220", key)["gained"]
        z[k] = a
    z["grupos"] = {
        k: {
            str(v): compact([r for r in rows if labels[r["key"]][k] == v])
            for v in sorted({labels[r["key"]][k] for r in rows})
        }
        for k in ["glove", "fingers", "law", "condition"]
    }
    a = z["adicional"]
    old, new = a["220"], a["puente"]
    z["pasaPuente"] = bool(
        new["hit"] > old["hit"]
        and new["valid"] > old["valid"]
        and new["precision"] >= old["precision"]
        and new["mae"] <= old["mae"]
        and new["large"] <= old["large"]
        and not a["nuevospuente"]
        and not z["archivo"]["nuevospuente"]
    )
    return z


if __name__ == "__main__":
    z = study()
    p = ROOT / "Auditoria.json"
    if not p.exists():
        p.write_text(json.dumps(z, indent=1, allow_nan=False) + "\n")
    assert read(p) == z
    print("Supera prueba adicional", z["pasaPuente"])
    data = group("Resultado")
    payload = {k: data[k] for k in ("sets", "bayes", "promote")}
    payload.update(audit=z)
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
