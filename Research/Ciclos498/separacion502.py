"""Exploración secundaria. Medir el orden de evidencias sin elegir otro umbral."""

from collections import Counter
import json
import numpy as np
from rutas502 import HERE
from evaluar502 import ARCHIVE
from metricas502 import TAGS, mark, target


def order(rows, key):
    # Una mano por curva con tres codificaciones. Las comparaciones por pares
    # remuestrean manos enteras en cada serie y conservan los dos modelos juntos.
    seeds = sorted({r["seed"] for r in rows})
    ids = {s: i for i, s in enumerate(seeds)}
    ix = np.array([ids[r["seed"]] for r in rows])
    y = np.array([(r["T"] >= 8 if key == "late" else bool(r["T"])) for r in rows])
    if not y.any() or y.all():
        return None
    rng = np.random.default_rng(502)
    weights = np.zeros((10000, len(ids)), dtype=np.int32)
    for tag in TAGS:
        group = sorted({ids[r["seed"]] for r in rows if r["tag"] == tag})
        if group:
            weights[:, group] = rng.multinomial(
                len(group), np.ones(len(group)) / len(group), size=10000
            )
    nums = []
    d = weights[:, ix[y]].sum(1) * weights[:, ix[~y]].sum(1)
    valid = d > 0
    value = {}
    for model in ["dual", "neural"]:
        p = np.array([r[model][key] for r in rows])
        gap = p[y, None] - p[~y][None, :]
        score = (gap > 0) + 0.5 * (gap == 0)
        value[model] = float(score.mean())
        mat = np.zeros((len(ids), len(ids)))
        np.add.at(mat, (ix[y, None], ix[~y][None, :]), score)
        nums.append(np.sum((weights @ mat) * weights, axis=1))
    delta = (nums[1] - nums[0])[valid] / d[valid]
    return dict(
        files=len(rows),
        hands=len(seeds),
        auc=value,
        delta=value["neural"] - value["dual"],
        ci=np.percentile(delta, [2.5, 97.5]).tolist(),
        valid=int(valid.sum()),
    )


def main():
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    v = [r for r in rows if r["valid"]]
    close = [r for r in v if 7.5 <= (r["T"] or 0) <= 8.5]
    result = {"llegada": order(v, "event"), "lado": order(close, "late")}
    for tag in TAGS:
        result[tag] = order([r for r in close if r["tag"] == tag], "late")
    for c in [0, 18, 28]:
        result[str(c)] = order([r for r in close if r["crf"] == c], "late")
    missed = [r for r in rows if target(r) and not r["502"]]
    result["abstenciones"] = dict(Counter(r["reason502"] for r in missed))
    # Altas de la variante sin filtro óptico por cada desenlace observado.
    extra = [r for r in rows if r["sinResidual"] and not r["502"]]
    result["soloSinFiltro"] = dict(
        Counter(
            "control"
            if not r["T"]
            else "objetivo"
            if target(r)
            else "previas"
            if r["T"] < 8
            else "posteriores"
            for r in extra
        )
    )
    result["fpSinFiltro"] = [r["key"] for r in extra if mark(r, r["sinResidual"])["fp"]]
    (HERE / "Separacion502.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
    for k, w in result.items():
        if isinstance(w, dict) and "auc" in w:
            print(k, w["hands"], *[round(x, 3) for x in [*w["auc"].values(), *w["ci"]]])
        else:
            print(k, w)


if __name__ == "__main__":
    main()
