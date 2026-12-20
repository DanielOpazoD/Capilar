"""Audita la intervención sobre la imagen. No deserializa event, start ni x de la captura."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np

from estres90 import (
    ARMS,
    BANDS,
    FOLDER,
    HERE,
    NAME,
    ROOT,
    SEEDS,
    atomic,
    design,
    digest,
    paths,
    read,
    schedule,
    series,
    sim,
)

CONTRASTS = {
    "perfusion": ((0, 1), (2, 3), (4, 5), (6, 7)),
    "light": ((0, 2), (1, 3), (4, 6), (5, 7)),
    "camera": ((0, 4), (1, 5), (2, 6), (3, 7)),
}


def latents(seed, rows):
    assert len(rows) == 8
    camera, A, E, T = design(seed)
    profile = []
    p = schedule(seed)
    for j, ((r, h, stage, amp), d) in enumerate(
        zip(series(NAME, seed), rows, strict=True)
    ):
        if j == 0:
            k0 = round(r["start"] * 30)
            clock = np.arange(-k0, 301) / 30
            xy = sim.material(h, r)[0][0]
            height, width = h.rest.shape[:2]
            lights, transforms = paths(p, width, height)
            assert np.isfinite(lights).all() and np.isfinite(transforms).all()
            assert np.all(lights[: int(p["lightStart"] * 30) + 1, 2] == 0)
            assert np.all(transforms[: int(p["cameraStart"] * 30) + 1] == np.eye(2, 3))
            assert np.ptp(lights[:, 0]) > 10 and np.ptp(transforms[:, 0, 2]) > 1.0
        assert (d["key"], d["index82"], d["seed"]) == (r["key"], j, seed)
        assert (d["camera81"], d["tissue81"], d["exposure81"]) == (camera, A, E)
        assert (d["arm90"], d["light90"], d["motion90"]) == (
            ARMS[j // 2],
            bool(j & 2),
            bool(j & 4),
        )
        assert (
            d["paired82"] == rows[j ^ 1]["key"] and d["clean82"] == rows[j % 2]["key"]
        )
        assert (
            d["schedule90"] == p and d["condition"] == stage and d["amplitude"] == amp
        )
        for field in (
            "start",
            "glove",
            "xy",
            "law",
            "release",
            "pressure",
            "atten",
            "duration",
            "rate",
            "pulse",
            "crf",
            "auto",
            "fingers",
            "condition",
            "amplitude",
        ):
            assert d[field] == rows[0][field]
        for field in ("case", "mode", "ceiling", "soft", "T", "fork"):
            assert d[field] == rows[j % 2][field]
        assert d["mode"] == r["mode"]
        profile.append(sim.fields(h, r, clock))
        y, ix, w, deficit, crossing = profile[-1]
        assert crossing == d["T"] == (None if j % 2 else T)
        assert np.isfinite(y).all() and np.isfinite(deficit).all()
        if j >= 2:
            for q in range(4):
                np.testing.assert_array_equal(profile[j % 2][q], profile[j][q])
        if j % 2:
            assert np.min(deficit) > 0.10
            ref = profile[j - 1]
            fork = int(np.flatnonzero(abs(ref[3] - deficit) > 1e-11)[0])
            assert fork == d["fork"] and fork > k0
            for a, b in ((ix, ref[1]), (w, ref[2])):
                np.testing.assert_array_equal(a, b)
            np.testing.assert_allclose(y[:fork], ref[0][:fork], atol=1e-9, rtol=0)
        else:
            first = np.flatnonzero(deficit <= 0.1000000001)[0]
            assert abs(clock[first] - T) < 1 / 30 + 1e-6
    return lights, transforms, xy, k0, width, height


def decoded(seed, rows, files):
    light, affine, xy, k0, w, h = latents(seed, rows)
    cfg = schedule(seed)
    first = {
        "perfusion": rows[1]["fork"],
        "light": k0 + int(cfg["lightStart"] * 30) + 1,
        "camera": k0 + int(cfg["cameraStart"] * 30) + 1,
    }
    frames = k0 + 301
    # Selección por trayectorias programadas. No depende de la clase ni de la imagen.
    active = set((np.argsort(-light[:, 2])[:10] + k0).tolist())
    displacement = np.linalg.norm(affine @ np.r_[xy, 1.0] - xy, axis=1)
    moved = set((np.argsort(-displacement)[:10] + k0).tolist())
    yy, xx = np.indices((h, w))
    cs, sn = np.cos(cfg["lightAngle"]), np.sin(cfg["lightAngle"])
    gains = [[] for _ in range(4)]
    motion = [[] for _ in range(4)]
    differences = {kind: [frames] * 4 for kind in first}
    streams = [
        cv.VideoCapture(str(f), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for f in files
    ]
    try:
        assert all(
            s.isOpened()
            and abs(s.get(cv.CAP_PROP_FPS) - 30) < 1e-6
            and s.get(cv.CAP_PROP_FRAME_COUNT) == frames
            for s in streams
        )
        for k in range(frames):
            x = [s.read()[1] for s in streams]
            assert all(im is not None and im.shape == (h, w, 3) for im in x)
            for kind, pairs in CONTRASTS.items():
                for index, (a, b) in enumerate(pairs):
                    if differences[kind][index] == frames and not np.array_equal(
                        x[a], x[b]
                    ):
                        assert k >= first[kind], (seed, k, kind, a, b)
                        differences[kind][index] = k
            if k in active:
                dx, dy, _ = light[k - k0]
                spot = xy + np.array([cs * dx - sn * dy, sn * dx + cs * dy]) * w / 90
                for index, (a, b) in enumerate(CONTRASTS["light"]):
                    u, v = spot if a < 4 else affine[k - k0] @ np.r_[spot, 1.0]
                    use = (xx - u) ** 2 + (yy - v) ** 2 <= (2.0 * w / 90) ** 2
                    assert use.any()
                    gains[index].append(float(x[b][use].mean() - x[a][use].mean()))
            if k in moved:
                for index, (a, b) in enumerate(CONTRASTS["camera"]):
                    expected = cv.warpAffine(
                        x[a], affine[k - k0], (w, h), borderMode=cv.BORDER_REPLICATE
                    )
                    raw = cv.absdiff(x[a], x[b]).mean()
                    residual = cv.absdiff(expected, x[b]).mean()
                    motion[index].append(float(residual / max(raw, 1.0e-6)))
        assert all(not s.read()[0] for s in streams)
    finally:
        for s in streams:
            s.release()
    assert max(differences["light"] + differences["camera"]) < frames
    return dict(
        seed=seed,
        protectedFrames=first,
        firstDifference=differences,
        indistinguishable=sum(k == frames for k in differences["perfusion"]),
        avgGainRGB=np.mean(gains, axis=1).tolist(),
        alignedErrorRatio=np.mean(motion, axis=1).tolist(),
        maxShift90=float(np.max(displacement) * 90 / w),
    )


def check(seed):
    rows = read(FOLDER / f"{seed}.json")
    files = []
    for d in rows:
        file = FOLDER / "clips" / (d["key"] + ".mp4")
        assert digest(file) == d["sha"]
        files.append(file)
        raw = ROOT / "raw" / (d["key"] + ".npz")
        with np.load(raw, allow_pickle=False) as data:
            assert set(data.files) == {"digest", "x", "event", "start"}
            assert data["digest"].item() == d["sha"]
    return rows, decoded(seed, rows, files)


def seal(workers):
    with ProcessPoolExecutor(workers, initializer=sim.pool_init) as pool:
        all_rows = []
        audit = []
        for i, (rows, checks) in enumerate(pool.map(check, SEEDS), 1):
            all_rows.extend(rows)
            audit.append(checks)
            if i % 8 == 0:
                print("audited", i, flush=True)
    assert len(all_rows) == 384
    ids = {r["key"] for r in all_rows}
    assert len(ids) == len(all_rows)
    assert (
        ids
        == {f.stem for f in (FOLDER / "clips").glob("*.mp4")}
        == {f.stem for f in (ROOT / "raw").glob("*.npz")}
    )
    assert len({r["sha"] for r in all_rows}) == len(all_rows)
    main = all_rows[::8]
    assert min(r["T"] for r in main) == 1.30 and max(r["T"] for r in main) == 9.50
    strata = Counter(
        (
            r["camera81"],
            r["tissue81"] > 1,
            int(np.searchsorted([4.0, 6.0, 8.0], r["T"], side="right")),
        )
        for r in main
    )
    assert len(strata) == len(BANDS) * 4 and set(strata.values()) == {3}
    light = np.array([r["avgGainRGB"] for r in audit])
    movement = np.array([r["alignedErrorRatio"] for r in audit])
    assert np.isfinite(light).all() and np.isfinite(movement).all()
    report = dict(
        hands=len(main),
        videos=len(all_rows),
        fps=30,
        gloves=sum(r["glove"] for r in main),
        bands=[list(b) for b in BANDS],
        cells=len(strata),
        perCell=3,
        pairsByIntervention=4 * len(main),
        earlyDifferences=0,
        identicalStopPairs=sum(r["indistinguishable"] for r in audit),
        lightMeanGainRGB=np.mean(light, axis=0).tolist(),
        lightPositive=int((light > 0).sum()),
        medianErrorRatio=np.median(movement, axis=0).tolist(),
        alignmentImproved=int((movement < 1).sum()),
        details=audit,
    )
    # Las comparaciones se publican sin seleccionar o descartar tomas.
    atomic(ROOT / "intervencion.json", report)
    atomic(ROOT / f"{NAME}.json", all_rows)
    stamp = dict(
        hands=len(main),
        videos=len(all_rows),
        raw=len(ids),
        group=NAME,
        sha256={
            name: digest(ROOT / name) for name in ("reto.json", "intervencion.json")
        },
        code={
            name: digest(HERE / name)
            for name in ("estres90.py", "auditar90.py", "entorno.sh")
        },
    )
    atomic(ROOT / "ready.json", stamp)
    print("READY", stamp, flush=True)
