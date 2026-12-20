"""Comparación ciega en ventanas de las doce películas públicas del panel 82."""

import json
from pathlib import Path

import numpy as np
from diagnostico import decode, diagnose

PANEL = Path(__file__).resolve().parents[2] / "Invariancia82"


def public_examples():
    html = (PANEL / "Panel.html").read_text()
    cases = json.JSONDecoder().raw_decode(html.split("const d=", 1)[1])[0]["examples"]
    files = {p.name for p in PANEL.glob("Caso*-*.mp4")}
    assert len(cases) == 5 and len(files) == 12
    for c in cases:
        for item in c["items"]:
            name = item["file"]
            files.remove(name)
            yield PANEL / name, c["seed"], bool(c["glove"]), float(item["start"])
    assert not files


def windows(t, x, start):
    # La verdad se usa solo para construir y puntuar los recortes.
    for name, a, b, positive in [
        ("completa", 0, t[-1] + 1, True),
        ("conEntradaHasta045", 0, start + 0.45, True),
        ("conEntradaHasta150", 0, start + 1.5, True),
        ("breve360", start - 1.40, start + 2.20, True),
        ("breve160", start - 0.70, start + 0.90, True),
        ("soloEntrada", 0, start - 0.15, False),
        ("soloDespues", start + 1.0, start + 4.60, False),
        ("colaTardia", start + 5.0, start + 8.60, False),
    ]:
        indices = (t >= a - 1e-6) & (t < b - 1e-6)
        u = t[indices]
        assert len(u) > 8
        yield name, u - u[0], x[indices], float(start - u[0]) if positive else None


def summarize(items, k):
    ref = [r["ref"] is not None for r in items]
    assert all(ref) or not any(ref)
    called = [r for r in items if r[k] is not None]
    n = len(items)
    a = dict(
        clips=n,
        manos=len({r["mano"] for r in items}),
        candidatos=len(called),
        abstenciones=n - len(called),
        manosConCandidato=len({r["mano"] for r in called}),
    )
    if not any(ref):
        a.update(falsosDeMovimiento=len(called))
        return a
    errors = [r[k] - r["ref"] for r in called]
    a.update(
        dentro100ms=sum(abs(v) < 0.1 for v in errors),
        dentro200ms=sum(abs(v) < 0.2 for v in errors),
        antes100ms=sum(v <= -0.1 for v in errors),
        despues100ms=sum(v >= 0.1 for v in errors),
        maeS=float(np.mean(np.abs(errors))) if called else None,
        sesgoS=float(np.mean(errors)) if called else None,
        manosTodasDentro100ms=sum(
            all(
                r[k] is not None and abs(r[k] - r["ref"]) < 0.1
                for r in items
                if r["mano"] == seed
            )
            for seed in {r["mano"] for r in items}
        ),
    )
    return a


def audit():
    groups = {}
    for path, hand, glove, start in public_examples():
        t, x = decode(path)
        for name, u, y, ref in windows(t, x, start):
            result = diagnose(u, y)
            candidates = result["candidatosMovimientoS"]
            groups.setdefault(name, []).append(
                dict(
                    mano=hand,
                    guante=glove,
                    ref=ref,
                    lector=result["lector"]["motivo"],
                    **candidates,
                )
            )
    report = {}
    for name, items in groups.items():
        motives = [r["lector"] for r in items]
        report[name] = dict(
            motivos={s: motives.count(s) for s in sorted(set(motives))},
            manosConGuante=len({r["mano"] for r in items if r["guante"]}),
            **{k: summarize(items, k) for k in candidates},
        )
    return report


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=1, allow_nan=False))
