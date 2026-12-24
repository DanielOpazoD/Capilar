"""Contrastes factoriales emparejados en recuperaciones históricas subestimadas.

La selección de casos y las diferencias de película con su control hacen de
este un diagnóstico del simulador separado de los predictores.
"""

from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import json
import math
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/ciclos498/factorial"
OLD = HERE.parent / "Ciclos492/Evaluacion496.jsonl"
CASES = ("llega", "detenida")
CRFS = (0, 18, 28)


@lru_cache
def hands():
    d = {}
    for r in map(json.loads, OLD.read_text().splitlines()):
        if r["T"] and r["T"] >= 8 and r["496"] and r["496"]["side"] == -1:
            d.setdefault(r["seed"], []).append(r["crf"])
    assert len(d) == 16 and sum(map(len, d.values())) == 21
    return d


def claims():
    """Acotar la observación en el reloj físico, incluyendo el desfase de retirada."""
    out = {}
    for r in map(json.loads, OLD.read_text().splitlines()):
        if r["T"] is None or r["crf"] not in hands().get(r["seed"], ()):
            continue
        p = r["496"]
        end = 30 * (p["at"] - r["start"])
        assert p["side"] == -1 and p["t"] < 8 and abs(end - round(end)) < 1e-4
        out[r["seed"], r["crf"]] = dict(
            frame=math.floor(30 * (p["t"] + r["origin"] - r["start"])),
            decision=round(end),
            sha=r["sha"],
            target=round(r["T"] * 30),
        )
    assert len(out) == 21
    return out


def setup():
    import escenas366 as sim
    import banco496 as old
    import cv2 as cv

    sim.SETS = old.GROUPS
    sim.B = ROOT
    sim.init()
    cv.setNumThreads(1)


def capture(seed, arm, neighbor):
    """Desdoblar traslaciones solo después de construir una película RGB común."""
    import banco496 as old
    import banco69
    import subprocess
    import numpy as np
    from io import BytesIO
    from types import SimpleNamespace
    from unittest.mock import patch
    from banco323 import g
    from banco354 import curve
    from factorial362 import Branch

    class Sequential(Branch):
        def __enter__(self):
            self.rates = (18,)
            self.streams = {
                k: SimpleNamespace(stdin=BytesIO(), returncode=0) for k in self.paths
            }
            return self

        def __exit__(self, *exc):
            super().__exit__(*exc)
            if exc[0] is not None:
                return False
            for key, stream in self.streams.items():
                data = stream.stdin.getbuffer()
                assert sha256(data).hexdigest() == self.feed[key].hexdigest()
                for crf in CRFS:
                    args = list(self.cmd[:-1])
                    args[args.index("-crf") + 1] = str(crf)
                    assert args[args.index("-threads") + 1] == "1"
                    if crf == 0:
                        args[args.index("libx264")] = "libx264rgb"
                        args[args.index("yuv420p")] = "rgb24"
                    dst = (
                        Path(self.cmd[-1])
                        if key[1] == 0 and crf == 18
                        else path(key[1], crf)
                    )
                    args[1:1] = ["-threads", "1", "-filter_threads", "1"]
                    subprocess.run([*args, str(dst)], input=data, check=True)
                del data
                stream.stdin.close()
            return False

    params = old.design(seed)
    assert seed in hands()
    dest = ROOT / "clips" / f"{seed}_{arm}_{neighbor}"
    dest.mkdir(exist_ok=True, parents=True)
    manifest = dest / "films.json"
    if manifest.exists():
        return json.loads(manifest.read_text())
    hist = json.loads((old.ROOT / f"meta/{seed}.json").read_text())
    first = old.GROUPS[params["tag"]].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, exposure81=1.0, crf=18)
    assert h.target == hist[0]["target"] and h.other == hist[0]["other"]
    assert cfg["fps"] == 30 and cfg["wave"]
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    t = np.arange(-n, 301) / 30
    rows = []
    for case in CASES:

        def path(shift, crf):
            return dest / f"{case}_{shift}_{crf}.mp4"

        stop = case == "detenida"
        r = dict(
            cfg,
            goal=None if stop else params["goal"],
            virtual=params["goal"],
            tissue81=params["contrast"],
            family=params["family"],
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=1 - params["limit"] if stop else 0.0,
            key=path(0, 18).stem,
            neighbor=bool(neighbor),
        )
        _, _, _, d, goal = curve(h, r, t)
        recovery = np.clip(1 - d[n:], 0, 1).round(10).tolist()
        assert old.labels(recovery)["90.0"] == goal == r["goal"]
        assert hist[3 * int(stop)]["recovery"] == recovery
        paths = {(params["light"], shift, 18): path(shift, 18) for shift in [0, 1]}
        pipe = Sequential(paths, h.rest.shape, n, seed, pos, tag="examen")
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, dest, cam, curve)
        assert pipe.index == n + 301
        for shift in (0, 1):
            feed = pipe.feed[params["light"], shift, 18].hexdigest()
            assert old.decode_rgb(path(shift, 0), pipe.index) == feed
            for c in CRFS:
                past = next(t for t in hist if t["case"] == case and t["crf"] == c)
                original = (
                    arm == params["arm"]
                    and neighbor == params["neighbor"]
                    and shift == params["motion"]
                )
                digest = sha256(path(shift, c).read_bytes()).hexdigest()
                if original:
                    assert (
                        past["feed"] == feed and past["raw"] == pipe.raw.hexdigest()
                    ), (seed, case, shift, arm, c)
                    assert digest == past["sha"], (seed, case, c, digest, past["sha"])
                rows.append(
                    dict(
                        seed=seed,
                        arm=arm,
                        neighbor=neighbor,
                        motion=shift,
                        crf=c,
                        case=case,
                        original=original,
                        raw=pipe.raw.hexdigest(),
                        feed=feed,
                        sha=digest,
                        path=str(path(shift, c).relative_to(ROOT)),
                        t0=n,
                        t90=round(params["goal"] * 30),
                        limit=params["limit"],
                        glove=bool(obs["glove"]),
                    )
                )
    tmp = manifest.with_suffix(".part")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(manifest)
    return rows


def perform(args):
    capture(*args)
    return args


def create(pilot=False):
    ROOT.mkdir(exist_ok=True, parents=True)
    work = list(product(hands(), (0, 2), (0, 1)))
    if pilot:
        import banco496 as old

        seed = work[0][0]
        p = old.design(seed)
        setup()
        return print(perform((seed, p["arm"], int(p["neighbor"]))))
    with ProcessPoolExecutor(3, initializer=setup) as pool:
        for i, row in enumerate(pool.map(perform, work)):
            print(i + 1, row, flush=True)


def read_pair(active, stop):
    """Comparar todo el cuadro para la primera divergencia y canal verde para su dirección."""
    import cv2 as cv
    import numpy as np

    cv.setNumThreads(1)
    n = active["t0"]
    assert active["t0"] == stop["t0"]
    assert active["case"] == "llega" and stop["case"] == "detenida"
    assert all(
        active[k] == stop[k]
        for k in ("seed", "neighbor", "arm", "motion", "crf", "t90", "glove", "limit")
    )

    # Decodificar cada película por separado, un solo hilo de FFmpeg.
    def decoded(row):
        path = ROOT / row["path"]
        assert sha256(path.read_bytes()).hexdigest() == row["sha"]
        cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        try:
            assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-5
            assert round(cap.get(cv.CAP_PROP_FRAME_COUNT)) == n + 301
            for i in range(n + 301):
                ok, img = cap.read()
                assert ok and round(cap.get(cv.CAP_PROP_POS_FRAMES)) == i + 1
                yield img
        finally:
            cap.release()

    # El bloque previo a la retirada se comprueba por pares.
    first = None
    green = []
    start = n + 236
    before = []
    for i, frame in enumerate(decoded(active)):
        if i < start:
            before.append(sha256(frame).digest())
        else:
            green.append(frame)
    out = []
    for i, frame in enumerate(decoded(stop)):
        if i < start:
            if first is None and before[i] != sha256(frame).digest():
                first = i - n
        else:
            x = green[i - start]
            if first is None and not np.array_equal(frame, x):
                first = i - n
            out.append(x[:, :, 1].astype(np.int16) - frame[:, :, 1])
    return first, out


def agreement(ref, coded):
    """Réplica del signo local de 496, sin inferir la región desde los videos comprimidos."""
    import numpy as np

    assert ref.ndim == 2 and ref.shape == coded.shape
    y, x = np.nonzero(ref)
    n = len(x)
    if not n:
        return [0, 0, 0, 0, int(np.count_nonzero(coded))]
    s = np.sign(ref[y, x]).astype(np.int32)
    p = s * np.sign(coded[y, x])
    w = ref.shape[1]
    shift = sum(int(s @ np.sign(coded[y, (x + m) % w])) for m in (w // 3, -(w // 3)))
    return [
        n,
        int((p > 0).sum()),
        int((p < 0).sum()),
        shift,
        int(np.count_nonzero((ref == 0) & (coded != 0))),
    ]


def metrics(trace, t):
    """Cinco cuadros finalizando exactamente en el instante preguntado."""
    assert 240 <= t <= 300
    w = trace[t - 240 : t - 235]
    assert len(w) == 5

    def gain(frame):
        n, same, opposite, shift, _ = frame
        return (2 * (same - opposite) - shift) / (2 * n) if n else 0.0

    return dict(
        persistent=int(
            all(
                n > 0 and same > opposite and gain(f) > 0
                for f in w
                for n, same, opposite, _, _ in (f,)
            )
        ),
        local=sum(gain(a) for a in w) / 5,
        sites=sum(a[0] for a in w) / 5,
        spill=sum(a[-1] for a in w) / 5,
    )


def read_cell(args):
    seed, arm, neighbor = args
    path = ROOT / "clips" / f"{seed}_{arm}_{neighbor}"
    buf = path / "films.json"
    rows = json.loads(buf.read_text())
    t = rows[0]["t90"]
    hist = json.loads(
        (HERE.parents[1] / f"build/ciclos492/banco/meta/{seed}.json").read_text()
    )
    tissue = next(
        i
        for i, (a, b) in enumerate(
            zip(hist[0]["recovery"], hist[3]["recovery"], strict=True)
        )
        if a != b
    )
    assert len(rows) == 12
    result = []
    for case in CASES:
        subset = [r for r in rows if r["case"] == case]
        assert len({r["raw"] for r in subset}) == 1
        for motion in (0, 1):
            assert len({r["feed"] for r in subset if r["motion"] == motion}) == 1
    for motion in (0, 1):
        ref = None
        for crf in CRFS:
            x, y = [r for r in rows if r["crf"] == crf and r["motion"] == motion]
            first, green = read_pair(x, y)
            if crf == 0:
                ref = green
            trace = [agreement(a, b) for a, b in zip(ref, green, strict=True)]
            views = {
                str(j): metrics(trace, j)
                for j in sorted(
                    {240, 255, 270, 285, *range(295, 301), t, t + 15, t + 30, t + 45}
                )
                if j <= 300
            }
            assert first is None or first >= tissue
            result.append(
                dict(
                    seed=seed,
                    arm=arm,
                    neighbor=neighbor,
                    motion=motion,
                    crf=crf,
                    t90=t,
                    limit=x["limit"],
                    glove=x["glove"],
                    first=first,
                    tissue=tissue,
                    sameFile=x["sha"] == y["sha"],
                    original=x["original"],
                    key=x["sha"],
                    control=y["sha"],
                    views=views,
                )
            )
    tmp = path / "analysis.part"
    tmp.write_text(json.dumps(result, allow_nan=False))
    tmp.replace(path / "analysis.json")
    return args


def read_all():
    jobs = list(product(hands(), (0, 2), (0, 1)))
    done = [
        args
        for args in jobs
        if not (ROOT / "clips" / "_".join(map(str, args)) / "analysis.json").exists()
    ]
    with ProcessPoolExecutor(3) as pool:
        for i, row in enumerate(pool.map(read_cell, done)):
            print(i + 1, row, flush=True)


def verify_original(rows):
    """Por cada mano se reproducen seis archivos históricos y las trazas correspondientes."""
    idx = {}
    col = json.loads((OLD.parent / "Colisiones496.json").read_text())
    for g in (col, col["extra"]):
        for r in g["pairs"]:
            idx[r["seed"], r["crf"]] = r["firstFrame"]
    old = json.loads((OLD.parent / "HuellaBanco496.json").read_text())
    traces = {}
    for g in (old, old["extra"]):
        for r in g["pairs"] + g["short"]["pairs"]:
            traces[r["seed"]] = r["trace"]
    n = 0
    for r in rows:
        if r["original"]:
            s, c = r["seed"], r["crf"]
            assert r["first"] == idx[s, c]
            if c != 0:
                trace = [
                    [count, same, opp, shift, spill]
                    for count, same, opp, spill, shift in traces[s][str(c)]
                ]
                for dt in range(0, len(trace) - 4, 15):
                    assert metrics(trace, 240 + dt) == r["views"][str(r["t90"] + dt)]
                    n += 1
    assert n == 120
    return n


def groups(rows):
    index = {}
    for r in rows:
        key = (r["seed"], r["arm"], r["neighbor"], r["motion"], r["crf"])
        assert key not in index
        index[key] = r
    arms = (0, 2)
    states = (0, 1)
    seeds = sorted({k[0] for k in index})
    assert set(index) == set(product(seeds, arms, states, states, CRFS))
    for s in seeds:
        rr = [v for k, v in index.items() if k[0] == s]
        assert len({(v["tissue"], v["t90"], v["limit"], v["glove"]) for v in rr}) == 1
        assert sum(v["original"] for v in rr) == 3
        assert all(v["first"] is None or v["first"] >= v["tissue"] for v in rr)
    return index, seeds


def view(row, label):
    k = row["t90"] + int(label[1:]) if label.startswith("+") else int(label)
    if k > 300:
        return {}
    a = row["views"][str(k)]
    return dict(a, different=int(row["first"] is not None and row["first"] <= k))


def rates(batch, label):
    from statistics import mean

    v = [view(r, label) for r in batch]
    v = [u for u in v if u]
    return dict(
        n=len(v),
        different=sum(u["different"] for u in v),
        persistent=sum(u["persistent"] for u in v),
        local=round(mean(u["local"] for u in v), 6) if v else None,
    )


def contrasts(index, seeds, label):
    """Efectos marginales, promediando primero las condiciones hermanas por mano."""
    import numpy as np
    from itertools import product

    matrix = {}
    for s in seeds:
        if not view(index[s, 0, 0, 0, 0], label):
            continue
        v = [
            view(index[s, arm, neighbor, motion, c], label)
            for arm, neighbor, motion, c in product((0, 2), (0, 1), (0, 1), CRFS)
        ]
        matrix[s] = np.array(
            [[r[k] for k in ("persistent", "different", "local")] for r in v]
        ).reshape(2, 2, 2, 3, 3)
    m = np.stack(list(matrix.values()))
    rng = np.random.default_rng(501)
    draw = rng.integers(0, len(m), (10000, len(m)))

    def estimate(x):
        # El intervalo describe heterogeneidad dentro de las manos seleccionadas.
        assert x.shape == (len(m), 3)
        ci = np.percentile(x[draw].mean(axis=1), [2.5, 97.5], axis=0)
        return dict(
            n=len(x),
            delta=x.mean(0).round(6).tolist(),
            interval=ci.T.round(6).tolist(),
            handsPositive=int(sum(x[:, 0] > 0)),
            handsNegative=int(sum(x[:, 0] < 0)),
        )

    effects = {}
    rates = m.mean((1, 2, 3))
    for a, b in ((0, 1), (0, 2), (1, 2)):
        effects[f"codec{CRFS[b]}vs{CRFS[a]}"] = estimate(rates[:, b] - rates[:, a])
    for i, name in enumerate(("camera", "neighbor", "shift"), 1):
        u = np.moveaxis(m, i, 1)
        delta = (u[:, 1] - u[:, 0]).mean((1, 2))
        for j, c in enumerate(CRFS):
            effects[f"{name}{c}"] = estimate(delta[:, j])
        effects[f"{name}28minus18"] = estimate(delta[:, 2] - delta[:, 1])
    for i, j, name in (
        (1, 2, "cameraNeighbor"),
        (1, 3, "cameraShift"),
        (2, 3, "neighborShift"),
    ):
        u = np.moveaxis(m, (i, j), (1, 2))
        interaction = (u[:, 1, 1] - u[:, 0, 1] - u[:, 1, 0] + u[:, 0, 0]).mean(1)
        for j, c in enumerate(CRFS):
            effects[f"{name}{c}"] = estimate(interaction[:, j])
    return effects


def timing(original):
    """Una película puede aportar evidencias posteriores a la cifra propuesta."""
    horizons = {
        "claimed": lambda r: r["claim"]["frame"],
        "halfAfter": lambda r: r["claim"]["frame"] + 15,
        "oneAfter": lambda r: r["claim"]["frame"] + 30,
        "at8": lambda r: 240,
        "actual": lambda r: r["t90"],
        "decision": lambda r: r["claim"]["decision"],
    }
    out = dict(
        n=len(original),
        persistentAtDecision=sum(
            view(r, str(r["claim"]["decision"]))["persistent"] for r in original
        ),
    )
    for name, when in horizons.items():
        out[name] = dict(
            identicalFrames=sum(
                r["first"] is None or r["first"] > when(r) for r in original
            ),
            identicalTissue=sum(r["tissue"] > when(r) for r in original),
        )
    return out


def late_windows(band):
    """Comparar las mismas ventanas tardías fijadas en el reloj físico."""

    def persists(r, frame):
        return bool(r["views"][str(frame)]["persistent"])

    return dict(
        n=len(band),
        identicalFiles=sum(r["sameFile"] for r in band),
        lost=sum(persists(r, 285) and not persists(r, 297) for r in band),
        gained=sum(not persists(r, 285) and persists(r, 297) for r in band),
        ever=sum(any(persists(r, j) for j in (255, 270, 285, 297)) for r in band),
        byMotion={
            f"{a}.{m}": sum(
                persists(r, 297) for r in band if r["arm"] == a and r["motion"] == m
            )
            for a, m in product((0, 2), (0, 1))
        },
    )


def summary(rows):
    index, seeds = groups(rows)
    labels = ["+0", "+15", "+30", "+45", "240", "255", "270", "285", "297", "300"]
    by_condition = {}
    for arm, neighbor, motion, c in product((0, 2), (0, 1), (0, 1), CRFS):
        batch = [index[s, arm, neighbor, motion, c] for s in seeds]
        by_condition[f"{arm}.{neighbor}.{motion}.{c}"] = {
            k: rates(batch, k) for k in labels
        }
    by_codec = {}
    band_codec = {}
    windows = {}
    for c in CRFS:
        pool = [r for r in rows if r["crf"] == c]
        by_codec[str(c)] = {k: rates(pool, k) for k in labels}
        band = [r for r in pool if 240 <= r["t90"] <= 255]
        windows[str(c)] = late_windows(band)
        band_codec[str(c)] = {k: rates(band, k) for k in labels}
    original = [r for r in rows if r.get("claim")]
    assert all(
        r["original"]
        and r["key"] == r["claim"]["sha"]
        and r["t90"] == r["claim"]["target"]
        for r in original
    )
    assert len(original) == 21
    effect = {k: contrasts(index, seeds, k) for k in labels}
    band_seeds = [s for s in seeds if 240 <= index[s, 0, 0, 0, 0]["t90"] <= 255]
    assert len(band_seeds) == 14
    return dict(
        byCodecBand=band_codec,
        lateWindowsBand=windows,
        effectsBand={
            k: contrasts(index, band_seeds, k) for k in ("+0", "+15", "240", "297")
        },
        conditions=by_condition,
        byCodec=by_codec,
        originalErrors={k: rates(original, k) for k in labels},
        timingAll=timing(original),
        timingBand=timing([r for r in original if 240 <= r["t90"] <= 255]),
        columns=["persistent", "different", "local"],
        effects=effect,
    )


def save():
    rows = []
    for s, arm, neighbor in product(hands(), (0, 2), (0, 1)):
        rows.extend(
            json.loads(
                (ROOT / "clips" / f"{s}_{arm}_{neighbor}" / "analysis.json").read_text()
            )
        )
    assert len(rows) == 384
    history = claims()
    for r in rows:
        pair = (r["seed"], r["crf"])
        if r["original"] and pair in history:
            r["claim"] = history[pair]
    out = dict(
        selection={str(k): v for k, v in hands().items()},
        proof=sha256(OLD.read_bytes()).hexdigest(),
        pairs=rows,
        matchedWindows=verify_original(rows),
        summary=summary(rows),
    )
    dest = HERE / "Contrastes501.json"
    dest.write_text(
        json.dumps(out, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        + "\n"
    )
    print(dest, len(rows))


if __name__ == "__main__":
    assert __debug__
    if "--measure" in sys.argv:
        read_all()
        save()
    elif "--report" in sys.argv:
        save()
    else:
        create("--pilot" in sys.argv)
