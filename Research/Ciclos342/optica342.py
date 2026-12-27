"""Referencias exteriores independientes de la señal del pulpejo. Solo recibe el video."""

import cv2 as cv
import numpy as np


def witnesses(t, frames, seg, xy):
    # Imagen en reposo y 38 ventanas. Nunca estimar la luz desde la zona que blanquea.
    rest = frames[t <= seg["before"]].mean(0).astype("f")
    grid = np.arange(38) * 0.25 + 0.5
    tv = t - seg["start"]
    means = []
    for j, g in enumerate(grid):
        m = (tv >= max(g - 0.125 - 1e-7, 0.46)) & (tv < g + 0.125 - 1e-7)
        if not np.any(m):
            raise ValueError("Ventana vacía")
        means.append(frames[m].mean(0).astype("f"))
    y, x = np.mgrid[4:77:4, 4:45:4]
    points = np.stack([x.ravel(), y.ravel()], -1).astype("f")

    def sample(frame, pts):
        f = cv.GaussianBlur(frame, (5, 5), 1.0)
        return cv.remap(f, pts[:, None, :], None, cv.INTER_LINEAR)[:, 0, ::-1]

    ref = sample(rest, points)
    # Descartar tejido probable y una corona alrededor de todos los puntos seleccionados.
    radius = max(6.0, float(np.linalg.norm(xy[0, 1:] - xy[0, 0], axis=1).max()))
    exterior = np.linalg.norm(points - xy[0, 0], axis=1) > radius * 1.9
    usable = (
        exterior
        & (ref.min(1) > 20)
        & (ref.max(1) < 238)
        & (ref[:, 0] < ref[:, 1] * 1.19)
    )

    def relief(img):
        # Alinear con estructura en la banda roja en vez de seguir el cambio del verde.
        u = img[:, :, 2]
        return np.clip(
            115 + 2.5 * (u - cv.GaussianBlur(u, (11, 11), 2)), 0, 255
        ).astype(np.uint8)

    initial = relief(rest)
    sectors = (points[:, 0] >= 24).astype(int) + 2 * (points[:, 1] >= 40)
    out = []
    for j, img in enumerate(means):
        now = relief(img)
        flow, valid, _ = cv.calcOpticalFlowPyrLK(
            initial, now, points, None, winSize=(11, 11), maxLevel=1
        )
        good = (
            valid[:, 0].astype(bool)
            & usable
            & (np.linalg.norm(flow - points, axis=1) < 7)
        )
        shift = (
            np.median(flow[good] - points[good], 0)
            if good.sum() >= 8
            else np.zeros(2, "f")
        )
        # Las áreas planas heredan la traslación común. No seguir una fuente puntual.
        track = points + shift
        local = good & (np.linalg.norm(flow - track, axis=1) < 1.5)
        track[local] = flow[local]
        rgb = sample(img, track)
        use = (
            usable
            & (rgb.min(1) > 15)
            & (rgb.max(1) < 247)
            & (rgb[:, 0] < rgb[:, 1] * 1.25)
        )
        use &= np.linalg.norm(track - xy[j + 1, 0], axis=1) > radius * 1.9
        d = 100 * np.log((rgb + 0.5) / (ref + 0.5))
        use &= abs(d).max(1) < 30
        record = np.zeros((4, 5), "f")
        for k in range(4):
            f = d[use & (sectors == k)]
            if len(f) < 4:
                continue
            center = np.median(f, 0)
            record[k, :3] = center
            record[k, 3] = len(f)
            record[k, 4] = np.median(abs(f - center))
        out.append(record)
    return np.stack(out)


def capture(path):
    from atlas80 import decode, extract, points, run, segment, tracker

    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return {"reject": seg}
    z, q = run(tracker(), x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    if isinstance(p, str):
        return {"reject": p}
    raw = extract(path, seg, p)
    xy = np.concatenate(
        [p["origin"][None, None] + (p["xy"][0] - p["xy"][0, 0])[None], p["xy"][14:]]
    )
    assert xy.shape == (39, 13, 2)
    ref = witnesses(t, x, seg, xy)
    assert np.isfinite(raw).all() and np.isfinite(ref).all()
    return {
        "start": float(seg["start"]),
        "raw": raw,
        "ref": ref,
        "center": xy[:, 0].astype("f"),
    }
