"""Descriptivo posterior a las pruebas. Los resultados por partición se conservan."""

from pathlib import Path
import json
from metricas460 import compare, interval

HERE = Path(__file__).resolve().parent


def generate():
    initial = list(
        map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())
    )
    validation = list(
        map(json.loads, (HERE / "Extra466.jsonl").read_text().splitlines())
    )
    history = json.loads((HERE / "Contraste466.json").read_text())
    veto = {r["key"] for r in history["exploratory"]["vetoes"]}
    for r in initial:
        r["466S"] = r["sinTiempo"]
        r["466V"] = None if r["key"] in veto else r["466S"]
    for r in validation:
        # La rutina histórica remuestrea solo examen y réplica. El resumen se limita a recuentos.
        assert r["tag"] == "extra"
    rows = initial + validation
    assert len(rows) == 576 and len({r["seed"] for r in rows}) == 64
    groups = {"todos": rows, "lentos": [r for r in rows if r["T"] and 6 <= r["T"] < 8]}
    d = {
        k: {
            m: compare(g, m, "460")
            for m in ("448", "454", "460", "466", "466S", "466V")
        }
        for k, g in groups.items()
    }
    d["safety"] = {m: compare(rows, "466", m) for m in ("448", "454", "460", "460R")}
    d["principalS"] = interval(initial, "460", "466S")
    (HERE / "Resumen466.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    generate()
