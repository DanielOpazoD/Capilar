"""Ensayo reproducible de luz488 en el histórico 484, sin leer bancos posteriores."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import cv2 as cv
import numpy as np
from recentrar481 import realign

import luz488

HERE = Path(__file__).resolve().parent
BANK = HERE.parents[1] / "build/ciclos480"
TAGS = ("desarrollo", "examen", "replica", "extra", "repeticion")
VALIDATION = {"extra", "repeticion"}


def video(row):
    with np.load(BANK / "local480" / (row["key"] + ".npz"), allow_pickle=False) as data:
        assert data["sha"].item() == row["sha"]
        samples = {k: data[k] for k in data.files if k not in ("summary", "sha")}
    current, diag = realign(samples or None, row["trajectory"])
    assert diag["used"] == row["recenter"]["used"]
    result = luz488.predict(current)
    json.dumps(result, allow_nan=False)
    return result


def describe(rows, estimates):
    output = []
    relevant = {r["seed"] for r in rows}
    bykey = {
        meta["key"]: meta
        for seed in relevant
        for meta in json.loads((BANK / f"banco/meta/{seed}.json").read_text())
    }
    for r, est in zip(rows, estimates, strict=True):
        meta = bykey[r["key"]]
        assert (
            r["sha"] == meta["sha"]
            and r["case"] == meta["case"]
            and r["T"] == meta["T"]
        )
        rec = {
            k: r[k]
            for k in (
                "tag",
                "seed",
                "case",
                "T",
                "crf",
                "glove",
                "light",
                "contrast",
                "motion",
                "neighbor",
            )
        }
        rec.update(
            past=r["occlusion"]["time"],
            new=est["time"],
            forecast=est["forecast"],
            reason=est["reason"],
            first=est["first"],
        )
        if r["case"] == "llega" and est["first"] == 0 and est["curve"]:
            true = np.array(meta["latent"])[::2]
            expected = true / true[0]
            # El mismo punto de partida y el mismo conjunto de cuadros para ambas rutas.
            mask = (
                (luz488.TIMES >= 7.5)
                & (luz488.TIMES <= 8.5)
                & np.isfinite(np.array(est["curve"], float))
            )
            if mask.sum() >= 2:
                for k in ("prior", "curve"):
                    diff = (np.array(est[k], float) - expected)[mask]
                    rec[k] = float(abs(diff).mean())
            # Segunda comparación contra el método 482, que ya corrige la luz.
            previous = np.asarray(r["occlusion"]["observed"], dtype=float)
            if previous.shape == expected.shape and np.isfinite(previous[0]):
                both = mask & np.isfinite(previous)
                if both.sum() >= 2:
                    rec["curve482"] = float(
                        np.mean(abs(previous[both] - expected[both]))
                    )
                    rec["curve488"] = float(
                        np.mean(
                            abs(np.array(est["curve"], float)[both] - expected[both])
                        )
                    )
        output.append(rec)
    return output


def average(xs):
    return round(float(np.mean(xs)), 5) if xs else None


def metric(rows):
    good = [r for r in rows if r["case"] == "llega"]
    assert len(good) * 3 == len(rows)
    out = dict(
        hands=len({r["seed"] for r in rows}),
        recoveries=len(good),
        controls=len(rows) - len(good),
    )
    for k in ("past", "new", "forecast"):
        errors = [abs(r[k] - r["T"]) for r in good if r[k] is not None]
        flags = Counter(
            r["case"] for r in rows if r[k] is not None and r["case"] != "llega"
        )
        out[k] = dict(
            n=len(errors),
            within=sum(v < 0.5 for v in errors),
            mae=average(errors),
            stopped=flags["detenida"],
            null=flags["nula"],
        )
    common = [r for r in good if r["new"] is not None and r["past"] is not None]
    out["paired"] = dict(
        n=len(common),
        old=average([abs(r["past"] - r["T"]) for r in common]),
        new=average([abs(r["new"] - r["T"]) for r in common]),
    )
    additional = [
        abs(r["new"] - r["T"])
        for r in good
        if r["new"] is not None and r["past"] is None
    ]
    out["additional"] = dict(
        n=len(additional),
        within=sum(v < 0.5 for v in additional),
        mae=average(additional),
    )
    matched = [r for r in good if "prior" in r]
    out["local"] = dict(
        n=len(matched),
        uncorrected=average([r["prior"] for r in matched]),
        corrected=average([r["curve"] for r in matched]),
    )
    curves = [r for r in good if "curve482" in r]
    out["against482"] = dict(
        n=len(curves),
        reference=average([r["curve482"] for r in curves]),
        corrected=average([r["curve488"] for r in curves]),
    )
    out["reasons"] = dict(Counter(r["reason"] for r in good))
    return out


def summarize(rows):
    report = {"all": metric(rows)}
    for field in ("crf", "light", "glove", "motion", "contrast", "neighbor"):
        for choice in sorted({r[field] for r in rows}):
            report[f"{field}-{choice}"] = metric(
                [r for r in rows if r[field] == choice]
            )
    return report


def main():
    if not __debug__:
        raise ValueError("Se requieren aserciones activas")
    allrows = []
    with ProcessPoolExecutor(2, initializer=cv.setNumThreads, initargs=(1,)) as pool:
        for tag in TAGS:
            rows = json.loads((BANK / f"aligned{tag}.json").read_text())
            outcomes = describe(rows, pool.map(video, rows, chunksize=5))
            allrows.extend(outcomes)
            print(tag, metric(outcomes), flush=True)
    study = [r for r in allrows if r["tag"] not in VALIDATION]
    held = [r for r in allrows if r["tag"] in VALIDATION]
    assert not {r["seed"] for r in study} & {r["seed"] for r in held}
    assert len(study) == 720 and len(held) == 576
    out = dict(
        sha256=sha256(Path(luz488.__file__).read_bytes()).hexdigest(),
        study=summarize(study),
        held=summarize(held),
    )
    (HERE / "Luz488.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
