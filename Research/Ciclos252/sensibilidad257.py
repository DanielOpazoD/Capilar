"""¿El cambio en aciertos depende de la frontera de medio segundo? Solo diagnóstico."""

from comparar257 import groups
from metricas257 import ROOT, compare, read
import json


def describe(rows):
    slow = [r for r in rows if 6 <= (r["T"] or 0) < 8]
    common = [r for r in slow if r["244"] and r["256"]]
    thresholds = [0.25, 0.4, 0.49, 0.50, 0.51, 0.60, 0.75, 1.0]

    def counts(cases):
        return {
            k: [sum(float(compare(r, k)[0]) < t for r in cases) for t in thresholds]
            for k in ("244", "256")
        }

    changes = []
    for r in common:
        a, b = [float(compare(r, k)[0]) for k in ("244", "256")]
        if (a < 0.5) != (b < 0.5):
            changes.append(dict(key=r["key"], before=a, after=b, shift=b - a))
    return dict(
        n=len(slow),
        shared=len(common),
        thresholds=thresholds,
        common=counts(common),
        total=counts(slow),
        changes=changes,
    )


if __name__ == "__main__":
    exam, confirm, _, _ = groups()
    data = {
        label: describe(rows)
        for label, rows in [
            ("exam", exam),
            ("confirm", confirm),
            ("pooled", exam + confirm),
        ]
    }
    dest = ROOT / "Sensibilidad.json"
    if not dest.exists():
        dest.write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")
    assert read(dest) == data
    print(data["pooled"])
