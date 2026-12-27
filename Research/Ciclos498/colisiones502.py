"""Verifica coincidencias exactas de píxeles y archivos en cada pareja con el mismo CRF."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from banco502 import CRFS, GROUPS, ROOT

HERE = Path(__file__).resolve().parent
TAGS = ("examen", "replica", "extra")
MARGIN = 15


def compare(job, frames=()):
    import cv2 as cv
    import numpy as np

    cv.setNumThreads(1)
    tag, x, y = job
    assert x["seed"] == y["seed"] and x["seed"] in GROUPS[tag]
    assert x["case"] == "llega" and y["case"] == "detenida"
    assert (
        x["start"] == y["start"] and x["crf"] == y["crf"] and x["frames"] == y["frames"]
    )
    assert x["feed"] != y["feed"]
    n = round(x["start"] * 30)
    cross = round(x["T"] * 30)
    stop = x["frames"] - 1
    assert n + cross + MARGIN <= stop
    green = []
    selected = set(frames)
    if selected:
        assert list(frames) == sorted(selected) and max(selected) + n + cross <= stop
    caps = []
    first = sustained = None
    run = 0
    try:
        for r in (x, y):
            path = ROOT / "clips" / (r["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == r["sha"]
            cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
            caps.append(cap)
            assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-5
        for i in range(stop + 1):
            a, p = caps[0].read()
            b, q = caps[1].read()
            assert a and b and p.shape == q.shape
            if i - n - cross in selected:
                green.append(p[:, :, 1].astype(np.int16) - q[:, :, 1].astype(np.int16))
            if sustained is not None:
                if len(green) == len(frames):
                    break
                continue
            if first is None:
                if np.array_equal(p, q):
                    continue
                first = i - n
            # Sensibilidad descriptiva a una divergencia regional en el canal verde.
            count = cv.countNonZero(
                cv.compare(cv.absdiff(p[:, :, 1], q[:, :, 1]), 2, cv.CMP_GE)
            )
            run = run + 1 if count >= 25 else 0
            if run == 3:
                sustained = i - n
                if len(green) == len(frames):
                    break
    finally:
        for cap in caps:
            cap.release()
    assert x["sha"] != y["sha"] or first is None
    result = {
        "seed": x["seed"],
        "tag": tag,
        "crf": x["crf"],
        "key": x["key"],
        "control": y["key"],
        "neighbor": x["neighbor"],
        "glove": x["glove"],
        "motion": x["motion"],
        "cell": x["cell"],
        "contrast": x["contrast"],
        "tissueFirst": next(
            i
            for i, (a, b) in enumerate(zip(x["recovery"], y["recovery"], strict=True))
            if a != b
        ),
        "T": x["T"],
        "limit": y["limit"],
        "firstFrame": first,
        "sustainedFrame": sustained,
        "sameFile": x["sha"] == y["sha"],
    }

    assert len(green) == len(frames)
    return (result, green) if frames else result


# También se pregunta si se puede distinguir cada pareja al alcanzar
# un plazo fijo desde la retirada. El grupo de 8 a 8,5 s nunca se recorta.
CLOCK = (240, 255, 270, 285, 300)


def landmark(active, maps):
    from huellaBanco502 import orientation, persistent

    out = []
    for frame in CLOCK:
        rgb = maps[0][frame]
        crfs = {}
        for crf in (18, 28):
            views = [
                orientation(maps[0][t], maps[crf][t])
                for t in range(frame - 4, frame + 1)
            ]
            flags = persistent(
                [
                    [
                        v[k]
                        for k in (
                            "reference",
                            "same",
                            "opposite",
                            "outside",
                            "shiftedSum",
                        )
                    ]
                    for v in views
                ]
            )
            crfs[str(crf)] = dict(
                local=views[-1]["local"], persistent=all(flags), net=views[-1]["net"]
            )
        out.append(dict(frame=frame, pixels=int((rgb != 0).sum()), crfs=crfs))
    return dict(seed=active["seed"], T=active["T"], points=out)


def fixed_report(rows, pairs):
    data = {"samples": rows, "frames": CLOCK, "groups": {}}
    for label, lo, hi in (
        ("all", 0, 10),
        ("lower", 7.5, 8),
        ("upper", 8, 256 / 30),
        ("late", 256 / 30, 10),
    ):
        selected = [r for r in rows if lo <= r["T"] < hi]
        if not selected:
            continue
        line = []
        for i, frame in enumerate(CLOCK):
            pts = [r["points"][i] for r in selected]
            bycodec = {}
            for crf in CRFS:
                encoded = [p for p in pairs if lo <= p["T"] < hi and p["crf"] == crf]
                assert len(encoded) == len(selected)
                item = dict(
                    indistinguishable=sum(
                        z["firstFrame"] is None or z["firstFrame"] > frame
                        for z in encoded
                    )
                )
                if crf:
                    item["persistent"] = sum(
                        p["crfs"][str(crf)]["persistent"] for p in pts
                    )
                bycodec[str(crf)] = item
            line.append(
                dict(
                    frame=frame,
                    n=len(selected),
                    crossed=sum(round(r["T"] * 30) <= frame for r in selected),
                    green=sum(p["pixels"] > 0 for p in pts),
                    crfs=bycodec,
                )
            )
        data["groups"][label] = line
    return data


def scene(task):
    # Una descodificación por vídeo para medir coincidencia y señal local.
    from huellaBanco502 import measure, samples

    tag, raw = task
    rows = json.loads(raw)
    active = rows[0]
    pairs = []
    maps = {}
    clockmaps = {}
    t90 = round(active["T"] * 30)
    fixed = {t + k for t in CLOCK for k in range(-4, 1)}
    request = tuple(sorted(set(samples(active)) | {k - t90 for k in fixed}))
    for c in CRFS:
        x, y = [r for r in rows if r["case"] != "nula" and r["crf"] == c]
        assert x["target"] == y["target"] == active["target"]
        assert x["start"] == y["start"] == active["start"] and x["T"] == active["T"]
        metric, decoded = compare((tag, x, y), request)
        index = dict(zip(request, decoded, strict=True))
        maps[c] = [index[offset] for offset in samples(active)]
        clockmaps[c] = {k: index[k - t90] for k in fixed}
        pairs.append(metric)
    return pairs, measure(active, maps), landmark(active, clockmaps)


def summarize(pairs):
    return {
        "n": len(pairs),
        "sameFile": sum(r["sameFile"] for r in pairs),
        "throughT90": sum(
            r["firstFrame"] is None or r["firstFrame"] > round(r["T"] * 30)
            for r in pairs
        ),
        "throughHalf": sum(
            r["firstFrame"] is None or r["firstFrame"] > round(r["T"] * 30) + MARGIN
            for r in pairs
        ),
        "throughEnd": sum(r["firstFrame"] is None for r in pairs),
        "beforeRelease": sum(
            r["firstFrame"] is not None and r["firstFrame"] < 0 for r in pairs
        ),
    }


def audit(tags):
    if not __debug__:
        raise RuntimeError("Se requieren las aserciones")
    meta = [
        (tag, (ROOT / "meta" / f"{s}.json").read_bytes())
        for tag in tags
        for s in GROUPS[tag]
    ]
    pairs = []
    signed = []
    fixed = []
    with ProcessPoolExecutor(2) as pool:
        for metrics, obs, clocks in pool.map(scene, meta):
            pairs.extend(metrics)
            signed.append(obs)
            fixed.append(clocks)
            if len(signed) % 4 == 0:
                print(tags, len(signed), flush=True)
    assert len(pairs) == len(CRFS) * len(meta)
    out = {
        "proof": sha256(b"".join(raw for _, raw in meta)).hexdigest(),
        "fps": 30,
        "marginFrames": MARGIN,
        "results": {
            f"{tag}/{c}": summarize(
                [r for r in pairs if r["tag"] == tag and r["crf"] == c]
            )
            for tag in tags
            for c in CRFS
        },
        "ranges": {
            f"{name}/{c}": summarize(
                [r for r in pairs if lo <= r["T"] < hi and r["crf"] == c]
            )
            for name, lo, hi in [
                ("antes8", 0, 8),
                ("prolongados", 8, 10),
                ("banda", 7.5, 256 / 30),
                ("entre7.5y8", 7.5, 8),
                ("entre8y8.5", 8, 256 / 30),
                ("desde8.53", 256 / 30, 10),
                ("total", 0, 10),
            ]
            for c in CRFS
        },
        "pairs": pairs,
    }
    out["support"] = {}
    out["clock"] = fixed_report(fixed, pairs)
    for c in CRFS:
        for label, lo, hi in [
            ("banda", 225, 255),
            ("inferior", 225, 239),
            ("superior", 240, 255),
        ]:
            rows = [
                p for p in pairs if lo <= round(p["T"] * 30) <= hi and p["crf"] == c
            ]
            out["support"][f"{label}/{c}"] = {
                key: [
                    sum(
                        p[key] is not None and p[key] <= round(p["T"] * 30) + shift
                        for p in rows
                    )
                    for shift in (0, 15, 30, 300)
                ]
                for key in ("firstFrame", "sustainedFrame")
            }
    for c in CRFS:
        print(c, summarize([r for r in pairs if r["crf"] == c]))
    from huellaBanco502 import report

    return out, report(signed, out["proof"])


def main():
    out, huella = audit(TAGS)

    (HERE / "HuellaBanco502.json").write_text(
        json.dumps(huella, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (HERE / "Colisiones502.json").write_text(
        json.dumps(out, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
