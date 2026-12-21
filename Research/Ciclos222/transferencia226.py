"""Parejas a resolución y tiempos idénticos. Nunca exportar los cuadros originales."""

import sys, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from anatomia222 import c, cv, np, analyze
from rutas222 import ROOT, T, LAST, read, write
from sello222 import verify


def frames(path, ts):
    v = cv.VideoCapture(str(path))
    frames = []
    try:
        while len(frames) < len(ts):
            ok, a = v.read()
            if not ok:
                break
            t = v.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not frames:
                start = t
            if abs(t - start - ts[len(frames)]) < 1e-5:
                frames.append(cv.resize(a, (144, 256), interpolation=cv.INTER_AREA))
    finally:
        v.release()
    assert len(frames) == len(ts)
    return np.stack(frames)


def small(frames):
    return np.stack(
        [cv.resize(a, (48, 80), interpolation=cv.INTER_AREA) for a in frames]
    )


def recode(a, crf):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "t.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-threads",
                "1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-s",
                "144x256",
                "-r",
                "30",
                "-i",
                "pipe:0",
                "-an",
                "-pix_fmt",
                "yuv420p",
                "-vcodec",
                "libx264",
                "-threads",
                "1",
                "-preset",
                "veryfast",
                "-crf",
                str(crf),
                str(out),
            ],
            input=a.tobytes(),
            check=True,
        )
        _, x = c.atlas80.decode(out)
        assert len(x) == len(a)
        return x


def test(pair):
    path, anchor = pair
    cv.setNumThreads(1)
    t, x = c.atlas80.decode(path)
    a = frames(path, t)
    if anchor is not None:
        sel = (t >= anchor - 1.5) & (t <= anchor + 1.4)
        t, x, a = t[sel], x[sel], a[sel]
        anchor -= t[0]
        t = t - t[0]

    def run(b):
        z = analyze(t, b)
        reverse = analyze(t[-1] - t[::-1], b[::-1])
        return dict(
            time=z["t"],
            old=z["old"],
            accepted=z["accepted"],
            reverse=reverse["accepted"],
            anchor=anchor,
        )

    return dict(
        original=run(x),
        scaled=run(small(a)),
        crf17=run(recode(a, 17)),
        crf35=run(recode(a, 35)),
    )


def table(rows):
    result = {}
    for k in rows[0]:
        data = [r[k] for r in rows]
        joint = [
            abs(r[k]["time"] - r["scaled"]["time"])
            for r in rows
            if r[k]["accepted"] and r["scaled"]["accepted"]
        ]
        err = [
            abs(r["time"] - r["anchor"])
            for r in data
            if r["accepted"] and r["anchor"] is not None
        ]
        result[k] = dict(
            n=len(data),
            old=sum(z["old"] for z in data),
            accepted=sum(z["accepted"] for z in data),
            reverse=sum(z["reverse"] for z in data),
            joint=len(joint),
            maxShift=max(joint, default=None),
            toggles=sum(r[k]["accepted"] != r["scaled"]["accepted"] for r in rows),
            mae=float(np.mean(err)) if err else None,
        )
    return result


if __name__ == "__main__":
    verify()
    if len(sys.argv) > 1:
        print(test((Path(sys.argv[1]), None)))
    else:
        from entradas156 import available

        src = list(available())
        files = [
            (p, None)
            for p, _, key in src
            if len(read(LAST / "compatibilidad" / (key + ".json"))) == 3
        ]
        sim = []
        for seed in range(12100001, 12100033):
            path = T / f"banco/173/prueba/{seed}.json"
            r = read(path)[seed % 2]
            sim.append((path.parent / "clips" / (r["key"] + ".mp4"), r["start"]))
        print(len(src), len(files), len(sim), flush=True)
        out = {"reviewed": len(src)}
        with ProcessPoolExecutor(2) as pool:
            for k, jobs in [("public", files), ("synthetic", sim)]:
                out[k] = table(list(pool.map(test, jobs)))
                print(k, out[k], flush=True)
        write(ROOT / "Transferencia.json", out)
