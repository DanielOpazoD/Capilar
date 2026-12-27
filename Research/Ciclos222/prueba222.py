from rutas222 import T, ROOT, BUILD, read, write
from anatomia222 import analyze, c, cv, np
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import sys, time


def cohort(dev):
    if dev:
        for k in (149, 155):
            for folder in ["prueba", "testigo"]:
                for file in sorted(
                    (BUILD / f"ciclos{k - 5}/{k}" / folder).glob("*.json")
                )[::3]:
                    yield file
    else:
        for label, start, n in [
            ("173/prueba", 12100001, 48),
            ("173/testigo", 12100101, 48),
            ("deriva/reto", 12200001, 48),
            ("estres/reto", 12300001, 96),
        ]:
            for j in range(n):
                yield T / f"banco/{label}/{start + j}.json"


def camera(x):
    # Usar el cuadro previo congelado y luego panear, girar y cambiar el brillo.
    phase = np.clip((np.arange(len(x)) - len(x) * 0.42) / 6, 0, 1)
    out = []
    for z in phase:
        m = cv.getRotationMatrix2D((24.0, 40.0), z * 4, 1.0 + 0.05 * z)
        m[:, 2] += np.array([7 * z, 2 * z])
        p = cv.warpAffine(x[0], m, (48, 80), borderMode=cv.BORDER_REFLECT)
        out.append((p * (1 + 0.13 * z)).clip(0, 255).astype("u1"))
    return np.stack(out)


def evaluate(file):
    i = int(file.stem)
    r = read(file)[i % 2]
    path = file.parent / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    t, x = c.atlas80.decode(path)
    anchor = r["start"]
    sel = (t >= anchor - 1.2 - 0.2 * (i % 4)) & (t <= anchor + 1.4)
    t, x = t[sel], x[sel]
    y = anchor - t[0]
    t = t - t[0]
    result = dict(
        normal=analyze(t, x),
        reverse=analyze(t[-1] - t[::-1], x[::-1]),
        camera=analyze(t, camera(x)),
    )
    assert not analyze(t, np.broadcast_to(x[:1], x.shape))["accepted"]
    return dict(
        key=r["key"],
        seed=r["seed"],
        target=y,
        center=r["xy"][0],
        glove=r["glove"],
        fingers=r["fingers"],
        **result,
    )


if __name__ == "__main__":
    dev = "--desarrollo" in sys.argv
    if not dev:
        from sello222 import verify

        verify()
    cv.setNumThreads(1)
    pending = list(cohort(dev))
    print(len(pending), flush=True)
    out = []
    with ProcessPoolExecutor(2) as pool:
        while pending:
            files = [f for f in pending if f.exists()]
            if not files:
                time.sleep(6)
            for a in pool.map(evaluate, files):
                out.append(a)
                if len(out) % 16 == 0:
                    print(len(out), flush=True)
            pending = [f for f in pending if f not in files]
    write(
        ROOT / ("Desarrollo222.json" if dev else "Retirada.json"),
        sorted(out, key=lambda v: v["seed"]),
    )
