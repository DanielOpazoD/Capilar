"""Comprobación de desarrollo en 478. Se excluye el banco de evaluación de 484."""

from collections import Counter
from pathlib import Path
import json

import cv2 as cv
import numpy as np

import oculto475
import oculto482

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "build/ciclos474"


def challenge(surface, duration, dropped):
    """Tapar un sector de la malla y reservar su color para comparar después."""
    x, visible, xy = oculto482._parse(surface, None)
    candidates = np.flatnonzero(
        visible[:, : duration + 1].all(1) & (visible.sum(1) >= 12)
    )
    if len(candidates) < 9:
        return
    # El mismo cuarto superior derecho para cada duración siempre que sea visible.
    order = np.argsort((xy[candidates] @ [1.0, -0.8]), kind="stable")
    chosen = candidates[order[-(len(candidates) // 4) :]]
    mask = visible.copy()
    mask[chosen, :duration] = False
    state = oculto482.reconstruct(x, mask, xy)
    if state is None:
        raise AssertionError("Sin anclas pese a 9 celdas visibles")
    idx = state["index"]
    region = np.isin(idx, chosen)
    hidden = region[:, None] & state["fill"][:, :duration]
    # Medir sobre los mismos puntos. Error en porcentaje del contraste local
    # que realmente se midió a 0,5 s antes de simular la oclusión.
    ref = x[idx, :duration]
    estimate = state["y"][:, :duration] * state["a"][:, None]
    carry = x[idx, duration, None]
    scale = 100 / x[idx, 0, None].clip(min=2)
    spatial = (abs(estimate - ref) * scale)[hidden]
    held = (abs(carry - ref) * scale)[hidden]
    delayed = []
    for z in surface["zones"]:
        if z["id"] in chosen:
            # Eliminar la amplitud original de los metadatos. Conservar sólo
            # el contraste absoluto que se observó una vez visible el sector.
            curve = [
                None if c is None else c * z["strength"] / 10.0 for c in z["curve"]
            ]
            curve[:duration] = [None] * duration
            delayed.append(dict(z, strength=10.0, curve=curve))
        else:
            delayed.append(z)
    p = oculto482.predict(dict(surface, zones=delayed))
    key = tuple(chosen)
    if key not in dropped:
        kept = [z for z in surface["zones"] if z["id"] not in chosen]
        dropped[key] = oculto482.predict(dict(surface, zones=kept))
    return dict(
        attempt=len(chosen) * duration,
        spatial=spatial,
        held=held,
        p=p,
        drop=dropped[key],
    )


def sectors(surface):
    """Partición en cuatro sectores disjuntos por las medianas de x e y."""
    zones = surface["zones"]
    if len(zones) < 9:
        return []
    xy = np.array([z["xy"] for z in zones])
    order = np.lexsort((xy[:, 1], xy[:, 0]))
    trials = []
    for side in np.array_split(order, 2):
        ranks = np.lexsort((xy[side, 0], xy[side, 1]))
        for subset in np.array_split(side[ranks], 2):
            kept = [z for i, z in enumerate(zones) if i not in subset]
            trials.append(oculto482.predict(dict(surface, zones=kept)))
    return trials


def robustness(data):
    """Riesgo de selección espacial medido en archivos, sin contar clones como pasos nuevos."""
    present = [r for r in data if r["sectors"]]
    active = [r for r in present if r["T"]]
    controls = [r for r in present if not r["T"]]
    full = [r for r in active if r["current"]["time"]]
    allFour = [r for r in full if all(p["time"] is not None for p in r["sectors"])]

    def shifted(r):
        return any(
            (p["time"] >= 8) != (r["current"]["time"] >= 8)
            for p in r["sectors"]
            if p["time"]
        )

    def unstable(r):
        return any(
            abs(p["time"] - r["current"]["time"]) >= 0.5 - 1e-9
            for p in r["sectors"]
            if p["time"]
        )

    false = [r for r in controls if any(p["time"] for p in r["sectors"])]
    return dict(
        positives=len(active),
        available=len(full),
        retained=dict(
            sorted(
                Counter(
                    sum(bool(p["time"]) for p in r["sectors"]) for r in full
                ).items()
            )
        ),
        flipsAcross8=sum(shifted(r) for r in full),
        offByHalfSecond=sum(unstable(r) for r in full),
        allFour=clock([(r["T"], r["current"]) for r in allFour]),
        controls=len(controls),
        falseAny=len(false),
        falseAll=sum(all(p["time"] for p in r["sectors"]) for r in false),
        affectedSeeds=sorted({r["seed"] for r in false}),
        falseByCase=dict(Counter(r["case"] for r in false)),
    )


def rows():
    for tag in ["examen", "replica", "extra"]:
        maps = json.loads((CACHE / f"superficie478{tag}.json").read_text())
        for r in json.loads((CACHE / f"478{tag}.json").read_text()):
            surface = maps[r["key"]]["surface"]
            with np.load(
                CACHE / "local474" / (r["key"] + ".npz"), allow_pickle=False
            ) as z:
                assert r["sha"] == z["sha"].item()
                samples = {k: z[k] for k in z.files if k not in ("sha", "summary")}
            current = oculto482.predict(surface, samples or None)
            original = oculto475.predict(surface)
            dropped = {}
            masked = [challenge(surface, i, dropped) for i in (1, 2, 3)]
            yield dict(
                case=r["case"],
                limit=r["limit"],
                neighbor=r["neighbor"],
                T=r["T"],
                seed=r["seed"],
                crf=r["crf"],
                current=current,
                original=original,
                masked=masked,
                sectors=sectors(surface),
            )


def clock(cases):
    yes = [(t, p["time"]) for t, p in cases if p["time"] is not None and t is not None]
    delta = np.array([e - t for t, e in yes])
    return dict(
        positives=sum(t is not None for t, _ in cases),
        controls=sum(t is None for t, _ in cases),
        issued=len(delta),
        mae=float(abs(delta).mean()) if len(delta) else None,
        bias=float(delta.mean()) if len(delta) else None,
        hit=int((abs(delta) < 0.5).sum()),
        sameSide=sum((e >= 8) == (t >= 8) for t, e in yes),
        late=sum(t >= 8 for t, e in yes),
        lateDetected=sum(t >= 8 and e >= 8 for t, e in yes),
        shortAsLate=sum(t < 8 and e >= 8 for t, e in yes),
        false=sum(t is None and p["time"] is not None for t, p in cases),
    )


def report(rows):
    out = {}
    for name, sub in (
        ("all", rows),
        ("near", [r for r in rows if r["T"] and 7.5 <= r["T"] <= 8.5]),
        (
            "shared",
            [
                r
                for r in rows
                if r["T"] and r["current"]["time"] and r["original"]["time"]
            ],
        ),
    ):
        out[name] = {
            key: clock([(r["T"], r[key]) for r in sub])
            for key in ("original", "current")
        }
    out["sectors"] = robustness(rows)
    out["byCase"] = {}
    for case in ("llega", "detenida", "nula"):
        sub = [r["current"] for r in rows if r["case"] == case]
        out["byCase"][case] = dict(
            files=len(sub),
            forecasts=sum(p["forecast"] is not None for p in sub),
            filled=sum(p["filled"] for p in sub),
            recovered=sum(p["recovered"] for p in sub),
            reasons=dict(Counter(p["reason"] for p in sub)),
        )
    out["challenge"] = {}
    for i in range(3):
        sub = [r for r in rows if r["masked"][i]]
        a = [r["masked"][i] for r in sub if r["T"] is not None]
        spatial = np.concatenate([c["spatial"] for c in a])
        carry = np.concatenate([c["held"] for c in a])
        out["challenge"][str((i + 1) * 0.5)] = dict(
            positiveFilesWithReconstruction=sum(len(c["spatial"]) > 0 for c in a),
            hidden=sum(c["attempt"] for c in a),
            recovered=len(spatial),
            maeSpatial=float(spatial.mean()),
            maeCarry=float(carry.mean()),
            original=clock([(r["T"], r["current"]) for r in sub]),
            dropped=clock([(r["T"], r["masked"][i]["drop"]) for r in sub]),
            falseControls=[
                dict(
                    seed=r["seed"],
                    crf=r["crf"],
                    case=r["case"],
                    limit=r["limit"],
                    neighbor=r["neighbor"],
                    prior=r["current"]["reason"],
                    time=r["masked"][i]["p"]["time"],
                    score=r["masked"][i]["p"]["score"],
                    withoutRegion=r["masked"][i]["drop"]["time"],
                    restoredZones=r["masked"][i]["p"]["recovered"],
                    sensitivity=r["masked"][i]["p"]["sensitivity"],
                )
                for r in sub
                if not r["T"] and r["masked"][i]["p"]["time"] is not None
            ],
            masked=clock([(r["T"], r["masked"][i]["p"]) for r in sub]),
        )
    return out


if __name__ == "__main__":
    cv.setNumThreads(1)
    if not __debug__:
        raise ValueError("Se requieren las aserciones activas")
    data = list(rows())
    assert len(data) == 648 and len({r["seed"] for r in data}) == 72
    out = report(data)
    text = json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2)
    (HERE / "Resultados482.json").write_text(text + "\n")
    print(text)
