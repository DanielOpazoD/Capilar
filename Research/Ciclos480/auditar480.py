"""Auditoría externa del centro y del contacto. No requiere predicciones de tiempos."""

import json
import sys
from collections import Counter

import cv2 as cv
import numpy as np
from lote480 import HERE, WORK, OLD
from recentrar481 import direct, realign

Y, X = np.indices((256, 144))
cv.setNumThreads(1)


def read(path):
    return json.loads(path.read_text())


def distance(a, b):
    if a is not None and b is not None:
        return float(np.linalg.norm(np.asarray(a) - b))


def point(a, z, p):
    if a is None:
        return {}
    owner = p["owner"]
    ht, w = owner.shape
    i, j = ((np.array(a) + 0.5) * [w / 144, ht / 256]).astype(int)
    who = int(owner[j, i]) if 0 <= i < w and 0 <= j < ht else -1
    mass = z["zone"][(X - a[0]) ** 2 + (Y - a[1]) ** 2 <= 144].sum()
    return dict(
        error=distance(a, z["atlas"][0]),
        mass=float(mass),
        other=bool(who >= 0 and who != p["target"]),
        outside=bool(who < 0),
    )


def describe(r, a, b, c, d, z, p):
    u = dict(
        seed=r["seed"],
        case=r["case"],
        crf=r["crf"],
        motion=r["motion"],
        glove=r["glove"],
        neighbor=r["neighbor"],
        key=r["key"],
    )
    u["prior"] = point(c, z, p)
    u["proposal"] = point(a["anchor"], z, p)
    u["direct"] = bool(direct(a))
    u["reason"] = a["reason"]
    if d is not None:
        u["recentered"] = point(d["center"] if d["used"] else c, z, p)
        u["applied"] = bool(d["used"])
        u["alignment"] = d["reason"]
    u["old_tip"] = distance(b["tip"], z["atlas"][0])
    u["tip"] = distance(a["tip"], z["atlas"][0])
    if a["direction"] is not None:
        u["direction_ok"] = bool(a["direction"][0] * p["withdrawal"] > 0)
        disk = (X - a["anchor"][0]) ** 2 + (Y - a["anchor"][1]) ** 2 <= min(
            a["radius"], 22
        ) ** 2
        support = (p["mask"] > 0) & (p["owner"] == p["target"])
        actual = cv.resize(support.astype("f"), (144, 256), interpolation=cv.INTER_AREA)
        u["visible_area_error"] = float(abs(a["area"] - actual[disk].sum()))
        u["visible_fraction_error"] = u["visible_area_error"] / float(disk.sum())
    # Primer cuadro poscontacto común a los registros a 0,50 s del RGB.
    if (
        r["case"] == "llega"
        and r["crf"] == 0
        and a["trajectory"]
        and not z.get("nominal", False)
    ):
        idx = a["times"].index(0.5)
        if a["registered"][idx]:
            goal = z["trajectory"][0, 13]
            u["projected"] = distance(a["trajectory"][idx], goal)
            u["stationary"] = distance(a["anchor"], goal)
    return u


def rows(num, tag):
    from extension478 import banco478
    from repeticion484 import banco484

    bank = banco478 if num == 478 else banco484
    root = OLD if num == 478 else WORK
    prior = read(root / f"superficie{num}{tag}.json")
    tips = read(root / f"contacto{num}{tag}.json")
    new = read(WORK / f"trayectoria{num}{tag}.json")
    final = {}
    if num == 484:
        # Leer únicamente el diagnóstico del desplazamiento antes de la inferencia.
        saved = WORK / f"aligned{tag}.json"
        if saved.is_file():
            final = {v["key"]: v["recenter"] for v in read(saved)}
            assert set(final) == set(new)
    assert set(prior) == set(tips) == set(new)
    out = []
    for seed in bank.GROUPS[tag]:
        meta = read(bank.ROOT / f"meta/{seed}.json")
        assert len(meta) == 9
        with np.load(WORK / f"verdad480/{seed}.npz") as truth:
            z = {
                k: truth[k]
                for k in ("atlas", "zone", "trajectory", "sha", "nominal")
                if k in truth
            }
        with np.load(WORK / f"propiedad481/{seed}.npz") as f:
            p = dict(f)
        assert meta[0]["sha"] == str(z["sha"]) == str(p["sha"])
        assert np.allclose(p["atlas"], z["atlas"]) and np.isclose(z["zone"].sum(), 1.0)
        for rec in meta:
            k = rec["key"]
            track = {}
            rgb = rec["case"] == "llega" and rec["crf"] == 0
            if k not in final or rgb:
                with np.load(
                    root / ("local480" if num == 484 else "local474") / (k + ".npz"),
                    allow_pickle=False,
                ) as cache:
                    assert cache["sha"].item() == rec["sha"]
                    samples = {
                        col: cache[col]
                        for col in cache.files
                        if col not in ("summary", "sha")
                    }
                corrected, diag = realign(samples or None, new[k])
                if k in final:
                    assert final[k]["used"] == diag["used"]
                    if diag["used"]:
                        assert np.allclose(final[k]["center"], diag["center"])
                final[k] = diag
                if rgb and samples and not z.get("nominal", False):
                    times = samples["times"]
                    assert np.allclose(times, np.arange(0.5, 10.0, 0.5))
                    goal = z["trajectory"][:, 13]
                    for method, series in (
                        ("prior", samples),
                        ("recentered", corrected),
                    ):
                        err = np.linalg.norm(series["centers"] - goal, axis=1)
                        track[method] = [
                            float(v) if ok else None
                            for v, ok in zip(err, series["valid"], strict=True)
                        ]

            out.append(
                dict(
                    describe(
                        rec,
                        new[k],
                        tips[k],
                        prior[k]["center"]["anchor"],
                        final.get(k),
                        z,
                        p,
                    ),
                    tag=tag,
                    track=track,
                )
            )
    assert len(out) == len(new) == len(set(x["key"] for x in out))
    return out


def summary(values):
    x = [float(v) for v in values if v is not None]
    if not x:
        return dict(n=0)
    return dict(
        n=len(x),
        mean=round(float(np.mean(x)), 4),
        median=round(float(np.median(x)), 4),
        p95=round(float(np.quantile(x, 0.95)), 4),
        max=round(max(x), 4),
    )


def report(data):
    g = dict(n=len(data), hands=len(set(x["seed"] for x in data)))
    for k in ("prior", "proposal", "recentered"):
        if k not in data[0]:
            continue
        q = [r[k] for r in data if r[k]]
        g[k] = dict(
            distance=summary([r["error"] for r in q]),
            mass=summary([r["mass"] for r in q]),
            switch=sum(r["other"] for r in q),
            background=sum(r["outside"] for r in q),
            within5=sum(r["error"] <= 5 for r in q),
            beyond20=sum(r["error"] > 20 for r in q),
        )
        if k == "prior":
            continue
        paired = [r for r in data if r["prior"] and r[k]]
        if not paired:
            continue
        seeds = sorted({r["seed"] for r in paired})
        diffs = np.array(
            [
                np.mean(
                    [
                        r[k]["error"] - r["prior"]["error"]
                        for r in paired
                        if r["seed"] == seed
                    ]
                )
                for seed in seeds
            ]
        )
        se = np.random.default_rng(481).choice(diffs, (3000, len(seeds))).mean(1)
        g[k].update(
            pairs=len(paired),
            paired_hands=len(seeds),
            paired_mean_delta_px=round(float(diffs.mean()), 4),
            paired_CI95=np.quantile(se, [0.025, 0.975]).round(4).tolist(),
        )
    for k in [
        "old_tip",
        "tip",
        "visible_area_error",
        "visible_fraction_error",
        "projected",
        "stationary",
    ]:
        g[k] = summary([r.get(k) for r in data])
    for k in ("old_tip", "tip"):
        g[k]["beyond20"] = sum(r[k] is not None and r[k] > 20 for r in data)
        g[k]["within20"] = sum(r[k] is not None and r[k] <= 20 for r in data)
    g["withdrawal"] = dict(
        n=sum("direction_ok" in r for r in data),
        correct=sum(r.get("direction_ok", False) for r in data),
    )
    g["direct"] = sum(r["direct"] for r in data)
    g["direct_other"] = sum(
        r["direct"] and r["proposal"].get("other", False) for r in data
    )
    if "applied" in data[0]:
        g["applied"] = sum(r["applied"] for r in data)
        g["induced_other"] = sum(
            r["applied"]
            and r["recentered"].get("other", False)
            and not r["prior"].get("other", False)
            for r in data
        )
        g["veto"] = dict(
            Counter(
                r["alignment"]
                for r in data
                if r["proposal"].get("other", False) and not r["applied"]
            )
        )
    g["reasons"] = dict(Counter(r["reason"] for r in data))
    return g


def trajectory(data, lo, hi):
    methods = ("prior", "recentered")
    traces = [r["track"] for r in data if r["case"] == "llega" and r["crf"] == 0]
    if not traces:
        return {}
    errors = np.array(
        [[row.get(k, [None] * 19)[lo:hi] for k in methods] for row in traces], float
    )
    valid = np.isfinite(errors)
    paired = valid.all(1)
    a, b = errors[:, 0, :], errors[:, 1, :]
    hands = paired.any(1)
    result = dict(
        expected=paired.size,
        available_prior=int(valid[:, 0, :].sum()),
        available_recentered=int(valid[:, 1, :].sum()),
        hands_paired=int(hands.sum()),
        prior=summary(a[paired]),
        recentered=summary(b[paired]),
    )
    if hands.any():
        diffs = [np.mean((b - a)[i][paired[i]]) for i in np.flatnonzero(hands)]
        se = np.random.default_rng(481).choice(diffs, (3000, len(diffs))).mean(1)
        result.update(
            mean_delta_px=round(float(np.mean(diffs)), 4),
            paired_CI95=np.quantile(se, [0.025, 0.975]).round(4).tolist(),
        )
    return result


def groups(all_rows):
    pos = [r for r in all_rows if r["case"] == "llega"]
    out = dict(
        all=report(all_rows),
        llega=report(pos),
        rgb_full=trajectory(pos, 0, 19),
        rgb_late=trajectory(pos, 14, 17),
    )
    for k in ["nula", "detenida"]:
        out[k] = report([r for r in all_rows if r["case"] == k])
    for field in ("tag", "glove", "motion", "neighbor", "crf"):
        for value in sorted({r[field] for r in pos}):
            out[f"{field}-{value}"] = report([r for r in pos if r[field] == value])
    return out


def main():
    batch = sys.argv[1:] or [
        "478:examen,replica,extra",
        "484:examen,replica",
        "484:desarrollo",
        "484:extra",
        "484:repeticion",
    ]
    reports = {}
    combined = []
    for spec in batch:
        num, which = spec.split(":")
        data = [v for tag in which.split(",") for v in rows(int(num), tag)]
        reports[spec] = groups(data)
        if num == "484" and which != "desarrollo":
            combined.extend(data)
        (WORK / ("auditoria480_" + spec.replace(":", "_") + ".json")).write_text(
            json.dumps(data, allow_nan=False)
        )
        print(spec, reports[spec]["llega"])
    dest = HERE / "Anatomia481.json" if not sys.argv[1:] else WORK / "parcial481.json"
    if not sys.argv[1:]:
        assert len(combined) == len({v["key"] for v in combined}) == 128 * 9
        reports["484:examen,replica,extra,repeticion"] = groups(combined)
    tmp = dest.with_suffix(".partial")
    tmp.write_text(
        json.dumps(reports, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    tmp.replace(dest)


if __name__ == "__main__":
    main()
