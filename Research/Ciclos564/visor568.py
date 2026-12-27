"""Panel local con las curvas y las salidas completas de las pruebas de cámara."""

import json
import numpy as np
from anillo568 import A, B, inner, outer, analyze, unpack
from nativo568 import data
from serie564 import sensor
from lotes564 import HERE
from transferir568 import simple, stress, transfer


def clean(arr, scale=100):
    return [int(round(float(v) * scale)) if np.isfinite(v) else None for v in arr]


def signal(doc):
    ring = doc["path"] == "camera"
    release = 4_000_000
    if ring:
        t, g, x, r = unpack(doc)
        z = x - r @ np.linalg.pinv(B).T @ A.T
        out = analyze(doc, release)
        methods = [out[k] for k in ("sinCorregir", "conTestigos")]
        verdict = [[q["cruceOptico"], q["estado"]] for q in methods]
    else:
        from contraste568 import contrast

        t, g, u, v = sensor(doc)
        x, z = u[:, :, 0], v[:, :, 0]
        r = np.empty((len(x), 0))
        out = contrast(doc, release)
        verdict = [[out[k]["original"], out[k]["motivo"]] for k in ("camara", "mov")]
    post = (t >= release) & (t <= release + 8000000)
    assert np.sum(post) == 241

    def curve(values):
        a = values[post].copy()
        if ring:
            a -= np.median(values[t < 1000000], axis=0)
            base = np.median(a[:2], axis=0)
            # Conservar los fragmentos a ambos lados de una interrupción en el
            # visor. La regla de emisión sí requiere continuidad completa.
            keep = base < -0.18
            reduce = np.mean
        else:
            rest = values[t < 1000000]
            noise = 1.4826 * np.median(abs(rest - np.median(rest, 0)), 0)
            base = a[0]
            keep = base < -np.maximum(0.18, 8 * noise)
            reduce = np.median
        if keep.sum() < (9 if ring else 7) or not keep[6]:
            return [None] * len(a)
        return clean(1 - reduce(a[:, keep] / base[keep], 1), 1000)

    raw = np.column_stack((x, r))[post]
    return dict(
        lines=[curve(x), curve(z)], rg=[clean(row, 1000) for row in raw], out=verdict
    )


def main():
    cases = []

    def add(group, ident, kind, ref, doc):
        cases.append(
            dict(
                group=group,
                label=ident.replace(".json", ""),
                kind=kind,
                ref=ref,
                **signal(doc),
            )
        )

    add(
        0,
        "Onda de luz",
        "llega",
        6.8,
        json.loads((HERE / "muestras/fixture568-limpia.json").read_text()),
    )
    add(
        0,
        "Pérdida de textura y exposición",
        "llega",
        7.0,
        json.loads((HERE / "muestras/fixture568.json").read_text()),
    )
    for item, doc in data():
        kind = item["kind"]
        add(
            1,
            item["file"],
            kind,
            item.get("d") if kind in ("llega", "pendiente") else None,
            doc,
        )
    for i, events in enumerate([simple, stress, transfer], 2):
        for e, doc in events():
            add(i, e["file"], e["kind"], e.get("t90"), doc)
    assert len(cases) == 144
    points = np.vstack((inner, outer)).tolist()
    template = (HERE / "visor.html.in").read_text()
    s = json.dumps(
        dict(cases=cases, points=points),
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    (HERE / "Capilar568.html").write_text(template.replace("/*DATA*/", s))
    print(len(cases), "escenas sintéticas incluidas")


if __name__ == "__main__":
    main()
